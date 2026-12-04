# Phase 7 (P7): Database Design and Entity-Relationship (ER) Specification

**Project:** Inventory and Stock-Out Analysis System  
**Academic Context:** B.Tech Second-Year Data Analytics Project (CSE — Data Science)  
**Domain:** Operations, IT, and Supply Chain Management  
**Target RDBMS:** Oracle Database (Oracle XE 21c / 23ai Free — Oracle SQL & PL/SQL)  
**Baseline Alignment:** Finalized SRS v2.0 (`SRS_Final_v2`), Project Master Context, and P4–P6 Cleaned CSV Schemas  
**Status:** Design Specification for Approval (No DDL SQL scripts generated yet)

---

## A. Database Design Explanation

### 1. Architectural Approach (Normalized Dimensional Star / Snowflake Hybrid)
To meet all functional and non-functional requirements of **SRS v2.0** (`FR08`–`FR16`, `NFR01`, `NFR03`–`NFR06`) while staying clean and manageable for a second-year engineering project, the Oracle database uses a **Third Normal Form (3NF) dimensional star-schema design** supported by one bridge table and two operational alert-management tables.

* **Master Dimension Tables (`DIM_*`):** Store descriptive attributes once (`DIM_DATE`, `DIM_PRODUCT`, `DIM_WAREHOUSE`, `DIM_SUPPLIER`) so product categories, warehouse capacities, and supplier lead-time contracts are never duplicated across thousands of daily sales or purchase-order rows.
* **Bridge Table (`BRIDGE_PRODUCT_SUPPLIER`):** Resolves the many-to-many relationship between products and suppliers cleanly, identifying each product's primary supplier (`is_primary_supplier = 1`) as well as secondary suppliers.
* **Transactional & Snapshot Fact Tables (`FACT_*`):** Store granular quantitative events—daily retail sales (`FACT_SALES`), point-in-time warehouse stock snapshots (`FACT_INVENTORY`), and historical supplier replenishment orders (`FACT_PURCHASE_ORDERS`).
* **Operational Alerting & Audit Tables (`INVENTORY_ALERTS`, `ALERT_EXECUTION_LOG`):** Persist the output of the idempotent Oracle PL/SQL procedure (`SP_GENERATE_STOCK_ALERTS`) and log every execution run, row count, and error state.

### 2. Column Provenance & Precision Governance
* **Provenance Separation:** Every column across all tables is explicitly classified as **Original (Kaggle)**, **Synthetic (Python `seed = 42`)**, or **Derived (Computed during cleaning, SQL views, or PL/SQL alerting)**. Tables carry `data_source` and `is_synthetic` (`0` = Kaggle, `1` = Synthetic) flags so synthetic records are never confused with real-world records.
* **High-Precision Rate Storage (`NFR01`):** Calculated rates and replenishment thresholds—Average Daily Demand (`ADD`), sample demand standard deviation ($\sigma_D$), Safety Stock (`SS`), and Reorder Point (`ROP`)—are typed as `NUMBER(14,4)` in Oracle so four decimal places are preserved prior to display rounding in Power BI.
* **Naming Consistency:** CSV headers in `lower_snake_case` map 1:1 to Oracle `UPPER_SNAKE_CASE` column identifiers.

---

## B. Entity List & Table Purposes

The database comprises **10 relational tables** organized into four logical groups:

| # | Oracle Table Name | Entity Type | Provenance | Business Purpose & SRS Alignment |
| :- | :--- | :--- | :--- | :--- |
| 1 | **`DIM_DATE`** | Dimension | Derived Calendar | Provides a continuous calendar hierarchy (`date_id`, year, quarter, month, week, day) supporting time-series SQL trend queries (`FR13`), `T_days` window checks (`BR01`), and Power BI date hierarchies (`FR17`). |
| 2 | **`DIM_PRODUCT`** | Dimension | Original (Kaggle) | Stores unique product master records (`P0001`–`P0020`), product names, categories, sub-categories, and catalog unit prices (`FR08`, `FR09`). |
| 3 | **`DIM_WAREHOUSE`** | Dimension | Synthetic (`seed=42`) | Stores warehouse locations (`WH001`–`WH020`) mapped deterministically to Kaggle `(Store ID, Region)` pairs along with city and storage capacity (`FR02`, `FR03`). |
| 4 | **`DIM_SUPPLIER`** | Dimension | Synthetic (`seed=42`) | Stores vendor master records (`SUP001`–`SUP008`), contracted lead times, and reliability tiers (`TIER_1_HIGH`, `TIER_2_MEDIUM`, `TIER_3_VARIABLE`) (`FR02`, `FR09`). |
| 5 | **`BRIDGE_PRODUCT_SUPPLIER`** | Associative / Bridge | Synthetic (`seed=42`) | Resolves many-to-many assignments between `DIM_PRODUCT` and `DIM_SUPPLIER`, flagging each SKU's primary supplier (`is_primary_supplier`) (`FR02`). |
| 6 | **`FACT_SALES`** | Fact (Transactional) | Hybrid (Kaggle Sales + Synthetic WH) | Stores cleaned daily retail sales transactions (`73,100` rows), quantities sold, unit prices, derived sales amounts, and `ZERO_SALES` flags (`FR06`, `FR09`, `FR10`). |
| 7 | **`FACT_INVENTORY`** | Fact (Snapshot) | Synthetic + Derived Cleaning | Stores point-in-time inventory balances per `(product_id, warehouse_id, snapshot_date)`, preserving `raw_stock_on_hand` alongside clamped `cleaned_stock_on_hand` and `on_order_qty` (`FR05`, `FR11`, `FR12`). |
| 8 | **`FACT_PURCHASE_ORDERS`** | Fact (Transactional) | Synthetic (`seed=42`) | Stores historical supplier replenishment orders (`order_date`, `receipt_date`, `ordered_qty`) and derived `actual_lead_time_days` to compute empirical mean lead time (`LT`) and variation ($\sigma_{\text{LT}}$) (`FR09`, `BR04`). |
| 9 | **`INVENTORY_ALERTS`** | Operational Alert Table | Derived (PL/SQL) | Populated idempotently by `SP_GENERATE_STOCK_ALERTS` via `MERGE` for items classified as `CRITICAL_ZERO_STOCK` or `WARNING_BELOW_ROP`, storing `ADD`, `SS`, `ROP`, `stock_cover_days`, and `recommended_order_qty` (`FR15`, `BR08`, `BR09`). |
| 10 | **`ALERT_EXECUTION_LOG`** | Audit / Log Table | Derived (PL/SQL) | Records every execution of `SP_GENERATE_STOCK_ALERTS` (`run_timestamp`, `snapshot_date`, `rows_merged`, `status`, `error_message`) for auditability and exception diagnostics (`FR15`). |

---

## C. Complete Table Structures (Oracle Data Types, Constraints & Field Provenance)

### 1. `DIM_DATE` (Calendar Dimension)
* **Purpose:** Central calendar lookup table ensuring consistent date grouping across `FACT_SALES`, `FACT_INVENTORY`, and `FACT_PURCHASE_ORDERS`.

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DATE_ID` | `NUMBER(8)` | `NOT NULL` | `PK_DIM_DATE` (Primary Key) | Derived | Surrogate integer date key in `YYYYMMDD` format (e.g., `20220101`). |
| `FULL_DATE` | `DATE` | `NOT NULL` | `UQ_DIM_DATE_FULL` (Unique) | Derived | Actual Oracle `DATE` value (`TRUNC` midnight). |
| `YEAR_NUM` | `NUMBER(4)` | `NOT NULL` | `CHK_DATE_YEAR` (`BETWEEN 2000 AND 2100`) | Derived | Four-digit calendar year (e.g., `2022`, `2023`, `2024`). |
| `QUARTER_NUM` | `NUMBER(1)` | `NOT NULL` | `CHK_DATE_QTR` (`IN (1, 2, 3, 4)`) | Derived | Calendar quarter (`1`–`4`). |
| `MONTH_NUM` | `NUMBER(2)` | `NOT NULL` | `CHK_DATE_MONTH` (`BETWEEN 1 AND 12`) | Derived | Numeric month (`1`–`12`). |
| `MONTH_NAME` | `VARCHAR2(12)` | `NOT NULL` | — | Derived | Full English month name (`January`–`December`). |
| `WEEK_OF_YEAR` | `NUMBER(2)` | `NOT NULL` | `CHK_DATE_WEEK` (`BETWEEN 1 AND 53`) | Derived | ISO/calendar week number (`1`–`53`). |
| `DAY_OF_WEEK` | `VARCHAR2(10)` | `NOT NULL` | — | Derived | Day name (`Monday`–`Sunday`). |

---

### 2. `DIM_PRODUCT` (Product Master Dimension)
* **Purpose:** Stores unique SKU attributes extracted from the Kaggle dataset without duplicating category or price metadata across fact rows.

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PRODUCT_ID` | `VARCHAR2(30)` | `NOT NULL` | `PK_DIM_PRODUCT` (Primary Key) | Original (Kaggle) | Unique SKU identifier (`P0001`–`P0020`). |
| `PRODUCT_NAME` | `VARCHAR2(150)` | `NOT NULL` | — | Derived / Original | Standardized descriptive product label (e.g., `Groceries SKU P0001`). |
| `CATEGORY` | `VARCHAR2(80)` | `NOT NULL` | — | Original (Kaggle) | Product category (`Clothing`, `Electronics`, `Furniture`, `Groceries`, `Toys`). |
| `SUB_CATEGORY` | `VARCHAR2(80)` | `NOT NULL` | — | Derived | Sub-category grouping (defaults to `'GENERAL'` when absent in source). |
| `UNIT_PRICE` | `NUMBER(12,2)` | `NOT NULL` | `CHK_PROD_PRICE` (`UNIT_PRICE > 0`) | Original (Kaggle) | Mean/catalog selling unit price in currency units. |
| `DATA_SOURCE` | `VARCHAR2(30)` | `NOT NULL` | — | Derived (Metadata) | Provenance label (`'KAGGLE'`). |
| `IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_PROD_SYN` (`IS_SYNTHETIC IN (0, 1)`) | Derived (Metadata) | `0` for Kaggle-sourced product records. |

---

### 3. `DIM_WAREHOUSE` (Warehouse Master Dimension)
* **Purpose:** Represents regional storage hubs mapped 1:1 to Kaggle `(Store ID, Region)` pairs (`WH001`–`WH020`).

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `WAREHOUSE_ID` | `VARCHAR2(30)` | `NOT NULL` | `PK_DIM_WAREHOUSE` (Primary Key) | Synthetic (`seed=42`) | Unique warehouse code (`WH001`–`WH020`). |
| `WAREHOUSE_NAME` | `VARCHAR2(100)` | `NOT NULL` | — | Synthetic (`seed=42`) | Descriptive hub name (e.g., `North Regional WH (S001)`). |
| `MAPPED_STORE_ID` | `VARCHAR2(20)` | `NOT NULL` | — | Original / Synthetic Link | Source Kaggle `Store ID` (`S001`–`S005`) linked to this warehouse. |
| `CITY` | `VARCHAR2(80)` | `NOT NULL` | — | Synthetic (`seed=42`) | Assigned warehouse city. |
| `REGION` | `VARCHAR2(50)` | `NOT NULL` | — | Original (Kaggle) | Geographic region (`East`, `North`, `South`, `West`). |
| `CAPACITY_UNITS` | `NUMBER(12,2)` | `NOT NULL` | `CHK_WH_CAP` (`CAPACITY_UNITS > 0`) | Synthetic (`seed=42`) | Maximum warehouse storage capacity in units. |
| `DATA_SOURCE` | `VARCHAR2(30)` | `NOT NULL` | — | Derived (Metadata) | Provenance label (`'SYNTHETIC'`). |
| `IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_WH_SYN` (`IS_SYNTHETIC IN (0, 1)`) | Derived (Metadata) | `1` for synthetically generated warehouse records. |

---

### 4. `DIM_SUPPLIER` (Supplier Master Dimension)
* **Purpose:** Stores synthetic vendor profiles (`SUP001`–`SUP008`), contracted lead times, and reliability classifications.

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SUPPLIER_ID` | `VARCHAR2(30)` | `NOT NULL` | `PK_DIM_SUPPLIER` (Primary Key) | Synthetic (`seed=42`) | Unique supplier code (`SUP001`–`SUP008`). |
| `SUPPLIER_NAME` | `VARCHAR2(120)` | `NOT NULL` | — | Synthetic (`seed=42`) | Vendor name (`Reliable Supply Partner 01`–`08`). |
| `CONTRACT_LEAD_TIME_DAYS` | `NUMBER(6,2)` | `NOT NULL` | `CHK_SUP_LT` (`CONTRACT_LEAD_TIME_DAYS > 0`) | Synthetic (`seed=42`) | Standard contracted delivery lead time in calendar days. |
| `RELIABILITY_TIER` | `VARCHAR2(30)` | `NOT NULL` | `CHK_SUP_TIER` (`IN ('TIER_1_HIGH', 'TIER_2_MEDIUM', 'TIER_3_VARIABLE')`) | Synthetic (`seed=42`) | Vendor delivery consistency tier. |
| `ON_TIME_RATE_PCT` | `NUMBER(5,2)` | `NOT NULL` | `CHK_SUP_OTR` (`BETWEEN 0 AND 100`) | Synthetic (`seed=42`) | Historical on-time delivery percentage. |
| `DATA_SOURCE` | `VARCHAR2(30)` | `NOT NULL` | — | Derived (Metadata) | Provenance label (`'SYNTHETIC'`). |
| `IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_SUP_SYN` (`IS_SYNTHETIC IN (0, 1)`) | Derived (Metadata) | `1` for synthetically generated supplier records. |

---

### 5. `BRIDGE_PRODUCT_SUPPLIER` (Product–Supplier Associative Table)
* **Purpose:** Models which suppliers supply each product (`DIM_PRODUCT` $\leftrightarrow$ `DIM_SUPPLIER`) and designates the primary replenishment vendor.

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PRODUCT_ID` | `VARCHAR2(30)` | `NOT NULL` | `PK_BRIDGE_PROD_SUP` (Composite PK, part 1), `FK_BPS_PRODUCT` | Synthetic (`seed=42`) | Foreign key referencing `DIM_PRODUCT(PRODUCT_ID)`. |
| `SUPPLIER_ID` | `VARCHAR2(30)` | `NOT NULL` | `PK_BRIDGE_PROD_SUP` (Composite PK, part 2), `FK_BPS_SUPPLIER` | Synthetic (`seed=42`) | Foreign key referencing `DIM_SUPPLIER(SUPPLIER_ID)`. |
| `IS_PRIMARY_SUPPLIER` | `NUMBER(1)` | `NOT NULL` | `CHK_BPS_PRIMARY` (`IS_PRIMARY_SUPPLIER IN (0, 1)`) | Synthetic (`seed=42`) | `1` if primary vendor for the SKU; `0` if backup vendor. |
| `DATA_SOURCE` | `VARCHAR2(30)` | `NOT NULL` | — | Derived (Metadata) | Provenance label (`'SYNTHETIC'`). |
| `IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_BPS_SYN` (`IS_SYNTHETIC IN (0, 1)`) | Derived (Metadata) | `1` for synthetically generated mapping rows. |

---

### 6. `FACT_SALES` (Daily Sales Fact Table)
* **Purpose:** Stores cleaned daily retail demand transactions (`73,100` rows from `2022-01-01` to `2024-01-01`) used to calculate `ADD` (`BR02`) and sample demand standard deviation $\sigma_D$ (`BR03`).

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SALE_ID` | `NUMBER GENERATED ALWAYS AS IDENTITY` | `NOT NULL` | `PK_FACT_SALES` (Primary Key) | Derived | Surrogate primary key uniquely identifying each cleaned sales row. |
| `DATE_ID` | `NUMBER(8)` | `NOT NULL` | `FK_SALES_DATE` | Derived from Kaggle `Date` | Foreign key referencing `DIM_DATE(DATE_ID)` (`YYYYMMDD`). |
| `SALE_DATE` | `DATE` | `NOT NULL` | — | Original (Kaggle) | Calendar date of sale (`TRUNC` date). |
| `STORE_ID` | `VARCHAR2(20)` | `NOT NULL` | — | Original (Kaggle) | Original store code (`S001`–`S005`). |
| `PRODUCT_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_SALES_PRODUCT` | Original (Kaggle) | Foreign key referencing `DIM_PRODUCT(PRODUCT_ID)`. |
| `WAREHOUSE_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_SALES_WAREHOUSE` | Synthetic Mapping | Foreign key referencing `DIM_WAREHOUSE(WAREHOUSE_ID)`. |
| `UNITS_SOLD` | `NUMBER(12,2)` | `NOT NULL` | `CHK_SALES_QTY` (`UNITS_SOLD >= 0`) | Original (Kaggle) | Daily units sold (`0` allowed for zero-sales rows; negative returns quarantined). |
| `UNITS_ORDERED` | `NUMBER(12,2)` | `NOT NULL` | `CHK_SALES_ORD` (`UNITS_ORDERED >= 0`) | Original (Kaggle) | Store replenishment units ordered on that date. |
| `UNIT_PRICE` | `NUMBER(12,2)` | `NOT NULL` | `CHK_SALES_PRICE` (`UNIT_PRICE > 0`) | Original (Kaggle) | Selling price per unit on that transaction row. |
| `SALES_AMOUNT` | `NUMBER(14,2)` | `NOT NULL` | `CHK_SALES_AMT` (`SALES_AMOUNT >= 0`) | Derived | Computed as `UNITS_SOLD * UNIT_PRICE`. |
| `ZERO_SALES_FLAG` | `VARCHAR2(20)` | `NOT NULL` | `CHK_SALES_ZFLAG` (`IN ('ZERO_SALES', 'HAS_SALES')`) | Derived (Cleaning) | `'ZERO_SALES'` when `UNITS_SOLD = 0`, else `'HAS_SALES'`. |
| `DATA_SOURCE` | `VARCHAR2(30)` | `NOT NULL` | — | Derived (Metadata) | Provenance label (`'KAGGLE_WITH_SYNTH_WH'`). |
| `WAREHOUSE_IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_SALES_WHSYN` (`IN (0, 1)`) | Derived (Metadata) | `1` indicating `WAREHOUSE_ID` was synthetically mapped onto Kaggle sales. |
| `IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_SALES_SYN` (`IN (0, 1)`) | Derived (Metadata) | `0` indicating core sales transaction originates from Kaggle. |

---

### 7. `FACT_INVENTORY` (Inventory Snapshot Fact Table)
* **Purpose:** Stores point-in-time inventory balances per `(product_id, warehouse_id, snapshot_date)` (`400` rows at snapshot `2024-01-01`), retaining raw stock alongside cleaned stock after negative-stock clamping (`FR05`).

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `INVENTORY_ID` | `VARCHAR2(40)` | `NOT NULL` | `PK_FACT_INVENTORY` (Primary Key) | Synthetic (`seed=42`) | Unique inventory snapshot identifier (`INV00001`–`INV00400`). |
| `SNAPSHOT_DATE` | `DATE` | `NOT NULL` | `FK_INV_DATE` | Synthetic (`seed=42`) | Snapshot evaluation date referencing `DIM_DATE(FULL_DATE)`. |
| `PRODUCT_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_INV_PRODUCT` | Synthetic (`seed=42`) | Foreign key referencing `DIM_PRODUCT(PRODUCT_ID)`. |
| `WAREHOUSE_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_INV_WAREHOUSE` | Synthetic (`seed=42`) | Foreign key referencing `DIM_WAREHOUSE(WAREHOUSE_ID)`. |
| `SUPPLIER_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_INV_SUPPLIER` | Synthetic (`seed=42`) | Foreign key referencing `DIM_SUPPLIER(SUPPLIER_ID)`. |
| `RAW_STOCK_ON_HAND` | `NUMBER(12,2)` | `NOT NULL` | — | Synthetic (Raw Audit) | Unclamped stock balance preserved for audit (allows `< 0` raw entries). |
| `CLEANED_STOCK_ON_HAND` | `NUMBER(12,2)` | `NOT NULL` | `CHK_INV_STK_NONNEG` (`CLEANED_STOCK_ON_HAND >= 0`) | Derived (Cleaning) | Cleaned available stock (`0` where `RAW_STOCK_ON_HAND < 0`). |
| `ON_ORDER_QTY` | `NUMBER(12,2)` | `NOT NULL` | `CHK_INV_OO_NONNEG` (`ON_ORDER_QTY >= 0`) | Synthetic (`seed=42`) | Open inbound purchase-order units used in `BR09` inventory position. |
| `ANOMALY_FLAG` | `VARCHAR2(40)` | `NOT NULL` | — | Derived (Cleaning) | Cleaning audit flag (`'NONE'`, `'NEGATIVE_STOCK_CLAMPED'`, `'MISSING_SAFETY_STOCK_RECOMPUTED'`). |
| `DATA_SOURCE` | `VARCHAR2(30)` | `NOT NULL` | — | Derived (Metadata) | Provenance label (`'SYNTHETIC'`). |
| `IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_INV_SYN` (`IN (0, 1)`) | Derived (Metadata) | `1` for synthetically generated inventory snapshots. |

*(Unique business key constraint `UQ_INV_SKU_WH_SNAP` enforced on `(PRODUCT_ID, WAREHOUSE_ID, SNAPSHOT_DATE)`.)*

---

### 8. `FACT_PURCHASE_ORDERS` (Historical Purchase Orders & Lead-Time Fact Table)
* **Purpose:** Stores cleaned supplier replenishment receipts (`71` valid rows after quarantining `PO00003`) to calculate empirical mean lead time (`LT`) and sample lead-time variation ($\sigma_{\text{LT}}$ when $N \ge 2$).

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PO_ID` | `VARCHAR2(40)` | `NOT NULL` | `PK_FACT_PO` (Primary Key) | Synthetic (`seed=42`) | Unique purchase order identifier (`PO00001`–`PO00072`, excluding quarantined rows). |
| `PRODUCT_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_PO_PRODUCT` | Synthetic (`seed=42`) | Foreign key referencing `DIM_PRODUCT(PRODUCT_ID)`. |
| `SUPPLIER_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_PO_SUPPLIER` | Synthetic (`seed=42`) | Foreign key referencing `DIM_SUPPLIER(SUPPLIER_ID)`. |
| `WAREHOUSE_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_PO_WAREHOUSE` | Synthetic (`seed=42`) | Foreign key referencing `DIM_WAREHOUSE(WAREHOUSE_ID)`. |
| `ORDER_DATE` | `DATE` | `NOT NULL` | `FK_PO_ORDER_DATE` | Synthetic (`seed=42`) | Date PO was placed; references `DIM_DATE(FULL_DATE)`. |
| `RECEIPT_DATE` | `DATE` | `NOT NULL` | `CHK_PO_DATES` (`RECEIPT_DATE >= ORDER_DATE`) | Synthetic (`seed=42`) | Date shipment arrived at the warehouse. |
| `ORDERED_QTY` | `NUMBER(12,2)` | `NOT NULL` | `CHK_PO_QTY_POS` (`ORDERED_QTY > 0`) | Synthetic (`seed=42`) | Units ordered on the purchase order. |
| `ACTUAL_LEAD_TIME_DAYS` | `NUMBER(8,2)` | `NOT NULL` | `CHK_PO_LT_NONNEG` (`ACTUAL_LEAD_TIME_DAYS >= 0`) | Derived | Realized lead time computed as `TRUNC(RECEIPT_DATE) - TRUNC(ORDER_DATE)`. |
| `DATA_SOURCE` | `VARCHAR2(30)` | `NOT NULL` | — | Derived (Metadata) | Provenance label (`'SYNTHETIC'`). |
| `IS_SYNTHETIC` | `NUMBER(1)` | `NOT NULL` | `CHK_PO_SYN` (`IN (0, 1)`) | Derived (Metadata) | `1` for synthetically generated purchase orders. |

---

### 9. `INVENTORY_ALERTS` (PL/SQL Generated Stock-Alert Table)
* **Purpose:** Stores actionable replenishment alerts (`CRITICAL_ZERO_STOCK` and `WARNING_BELOW_ROP` only; `NO_DEMAND` and `HEALTHY` excluded per `BR08` and `AC06`), maintained idempotently via `MERGE` inside `SP_GENERATE_STOCK_ALERTS`.

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ALERT_ID` | `NUMBER GENERATED ALWAYS AS IDENTITY` | `NOT NULL` | `PK_INVENTORY_ALERTS` (Primary Key) | Derived (Oracle) | Auto-incremented surrogate alert identifier. |
| `SNAPSHOT_DATE` | `DATE` | `NOT NULL` | `FK_ALERT_DATE` | Derived (PL/SQL) | Snapshot date evaluated; references `DIM_DATE(FULL_DATE)`. |
| `PRODUCT_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_ALERT_PRODUCT` | Derived (PL/SQL) | Foreign key referencing `DIM_PRODUCT(PRODUCT_ID)`. |
| `WAREHOUSE_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_ALERT_WAREHOUSE` | Derived (PL/SQL) | Foreign key referencing `DIM_WAREHOUSE(WAREHOUSE_ID)`. |
| `SUPPLIER_ID` | `VARCHAR2(30)` | `NOT NULL` | `FK_ALERT_SUPPLIER` | Derived (PL/SQL) | Foreign key referencing `DIM_SUPPLIER(SUPPLIER_ID)`. |
| `CURRENT_STOCK` | `NUMBER(12,2)` | `NOT NULL` | `CHK_ALERT_STK` (`CURRENT_STOCK >= 0`) | Derived (PL/SQL) | `CLEANED_STOCK_ON_HAND` at evaluation time. |
| `ON_ORDER_QTY` | `NUMBER(12,2)` | `NOT NULL` | `CHK_ALERT_OO` (`ON_ORDER_QTY >= 0`) | Derived (PL/SQL) | Open inbound stock at evaluation time. |
| `ADD_4DP` | `NUMBER(14,4)` | `NOT NULL` | `CHK_ALERT_ADD` (`ADD_4DP > 0`) | Derived (PL/SQL) | Average Daily Demand (`units/day`) stored at 4 decimal places. |
| `SS_4DP` | `NUMBER(14,4)` | `NOT NULL` | `CHK_ALERT_SS` (`SS_4DP >= 0`) | Derived (PL/SQL) | Safety Stock (`1.65 * sigma_D * sqrt(LT)`) stored at 4 decimal places. |
| `ROP_4DP` | `NUMBER(14,4)` | `NOT NULL` | `CHK_ALERT_ROP` (`ROP_4DP >= 0`) | Derived (PL/SQL) | Reorder Point (`ADD * LT + SS`) stored at 4 decimal places. |
| `STOCK_COVER_DAYS` | `NUMBER(12,2)` | `NULL` | `CHK_ALERT_SC` (`STOCK_COVER_DAYS >= 0`) | Derived (PL/SQL) | Remaining days of supply (`CURRENT_STOCK / ADD_4DP`). |
| `ALERT_TYPE` | `VARCHAR2(30)` | `NOT NULL` | `CHK_ALERT_TYPE` (`IN ('CRITICAL_ZERO_STOCK', 'WARNING_BELOW_ROP')`) | Derived (PL/SQL) | Actionable alert severity classification per `BR08`. |
| `RECOMMENDED_ORDER_QTY` | `NUMBER(12,2)` | `NOT NULL` | `CHK_ALERT_REC_QTY` (`RECOMMENDED_ORDER_QTY >= 0`) | Derived (PL/SQL) | Suggested replenishment units per `BR09` (`7`-day review cycle). |
| `ALERT_STATUS` | `VARCHAR2(20)` | `NOT NULL` | `CHK_ALERT_STATUS` (`IN ('OPEN', 'ACKNOWLEDGED', 'RESOLVED')`) | Derived (PL/SQL) | Operational workflow state (defaults to `'OPEN'`). |
| `GENERATED_AT` | `TIMESTAMP` | `NOT NULL` | — | Derived (Oracle) | System timestamp (`SYSTIMESTAMP`) when row was inserted or merged. |

*(Unique idempotency constraint `UQ_ALERT_SKU_WH_SNAP` enforced on `(PRODUCT_ID, WAREHOUSE_ID, SNAPSHOT_DATE)`.)*

---

### 10. `ALERT_EXECUTION_LOG` (PL/SQL Execution & Exception Audit Table)
* **Purpose:** Tracks every run of `SP_GENERATE_STOCK_ALERTS`, supporting idempotency verification (`AC08`) and structured exception logging (`FR15`).

| Column Name | Oracle Data Type | Nullability | Key / Constraint | Field Origin | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `LOG_ID` | `NUMBER GENERATED ALWAYS AS IDENTITY` | `NOT NULL` | `PK_ALERT_EXEC_LOG` (Primary Key) | Derived (Oracle) | Surrogate audit log ID. |
| `RUN_TIMESTAMP` | `TIMESTAMP` | `NOT NULL` | — | Derived (Oracle) | Timestamp when procedure executed (`SYSTIMESTAMP`). |
| `SNAPSHOT_DATE` | `DATE` | `NOT NULL` | — | Derived (PL/SQL) | Target inventory snapshot date evaluated. |
| `ROWS_MERGED` | `NUMBER(10)` | `NOT NULL` | `CHK_LOG_ROWS` (`ROWS_MERGED >= 0`) | Derived (PL/SQL) | Count of alert rows inserted/updated during run. |
| `RUN_STATUS` | `VARCHAR2(20)` | `NOT NULL` | `CHK_LOG_STATUS` (`IN ('SUCCESS', 'FAILED')`) | Derived (PL/SQL) | Execution outcome (`'SUCCESS'` or `'FAILED'`). |
| `ERROR_MESSAGE` | `VARCHAR2(4000)` | `NULL` | — | Derived (PL/SQL) | Oracle `SQLERRM` details when `RUN_STATUS = 'FAILED'`, else `NULL`. |

---

## D. Primary and Foreign Key Mapping Summary

| Child Table | Foreign Key Constraint Name | Child Column(s) | Parent Table | Parent Key Column(s) |
| :--- | :--- | :--- | :--- | :--- |
| `BRIDGE_PRODUCT_SUPPLIER` | `FK_BPS_PRODUCT` | `PRODUCT_ID` | `DIM_PRODUCT` | `PRODUCT_ID` |
| `BRIDGE_PRODUCT_SUPPLIER` | `FK_BPS_SUPPLIER` | `SUPPLIER_ID` | `DIM_SUPPLIER` | `SUPPLIER_ID` |
| `FACT_SALES` | `FK_SALES_DATE` | `DATE_ID` | `DIM_DATE` | `DATE_ID` |
| `FACT_SALES` | `FK_SALES_PRODUCT` | `PRODUCT_ID` | `DIM_PRODUCT` | `PRODUCT_ID` |
| `FACT_SALES` | `FK_SALES_WAREHOUSE` | `WAREHOUSE_ID` | `DIM_WAREHOUSE` | `WAREHOUSE_ID` |
| `FACT_INVENTORY` | `FK_INV_DATE` | `SNAPSHOT_DATE` | `DIM_DATE` | `FULL_DATE` |
| `FACT_INVENTORY` | `FK_INV_PRODUCT` | `PRODUCT_ID` | `DIM_PRODUCT` | `PRODUCT_ID` |
| `FACT_INVENTORY` | `FK_INV_WAREHOUSE` | `WAREHOUSE_ID` | `DIM_WAREHOUSE` | `WAREHOUSE_ID` |
| `FACT_INVENTORY` | `FK_INV_SUPPLIER` | `SUPPLIER_ID` | `DIM_SUPPLIER` | `SUPPLIER_ID` |
| `FACT_PURCHASE_ORDERS` | `FK_PO_ORDER_DATE` | `ORDER_DATE` | `DIM_DATE` | `FULL_DATE` |
| `FACT_PURCHASE_ORDERS` | `FK_PO_PRODUCT` | `PRODUCT_ID` | `DIM_PRODUCT` | `PRODUCT_ID` |
| `FACT_PURCHASE_ORDERS` | `FK_PO_SUPPLIER` | `SUPPLIER_ID` | `DIM_SUPPLIER` | `SUPPLIER_ID` |
| `FACT_PURCHASE_ORDERS` | `FK_PO_WAREHOUSE` | `WAREHOUSE_ID` | `DIM_WAREHOUSE` | `WAREHOUSE_ID` |
| `INVENTORY_ALERTS` | `FK_ALERT_DATE` | `SNAPSHOT_DATE` | `DIM_DATE` | `FULL_DATE` |
| `INVENTORY_ALERTS` | `FK_ALERT_PRODUCT` | `PRODUCT_ID` | `DIM_PRODUCT` | `PRODUCT_ID` |
| `INVENTORY_ALERTS` | `FK_ALERT_WAREHOUSE` | `WAREHOUSE_ID` | `DIM_WAREHOUSE` | `WAREHOUSE_ID` |
| `INVENTORY_ALERTS` | `FK_ALERT_SUPPLIER` | `SUPPLIER_ID` | `DIM_SUPPLIER` | `SUPPLIER_ID` |

---

## E. Relationship and Cardinality Explanation

1. **`DIM_DATE` $\rightarrow$ `FACT_SALES`, `FACT_INVENTORY`, `FACT_PURCHASE_ORDERS`, `INVENTORY_ALERTS` (`1 : N`):**  
   One calendar date in `DIM_DATE` can appear on zero, one, or many daily sales transactions, inventory snapshots, purchase orders, and stock alerts. Every fact date must exist in `DIM_DATE`.
2. **`DIM_PRODUCT` $\rightarrow$ `FACT_SALES`, `FACT_INVENTORY`, `FACT_PURCHASE_ORDERS`, `INVENTORY_ALERTS` (`1 : N`):**  
   Each SKU (`P0001`–`P0020`) appears across many daily sales rows (`731` days × `20` warehouses), `20` warehouse inventory snapshot rows, multiple historical purchase orders, and any triggered stock alerts.
3. **`DIM_WAREHOUSE` $\rightarrow$ `FACT_SALES`, `FACT_INVENTORY`, `FACT_PURCHASE_ORDERS`, `INVENTORY_ALERTS` (`1 : N`):**  
   Each regional warehouse (`WH001`–`WH020`) holds inventory for `20` products, receives multiple purchase orders, records daily regional sales, and generates warehouse-specific alerts.
4. **`DIM_PRODUCT` $\leftrightarrow$ `DIM_SUPPLIER` via `BRIDGE_PRODUCT_SUPPLIER` (`M : N` resolved into two `1 : N` links):**  
   A single product can be sourced from both a primary and a secondary supplier, and each supplier (`SUP001`–`SUP008`) supplies multiple products. `BRIDGE_PRODUCT_SUPPLIER` decomposes this many-to-many relationship cleanly with composite primary key `(PRODUCT_ID, SUPPLIER_ID)`.
5. **`DIM_SUPPLIER` $\rightarrow$ `FACT_INVENTORY`, `FACT_PURCHASE_ORDERS`, `INVENTORY_ALERTS` (`1 : N`):**  
   Each supplier fulfills many historical purchase orders (enabling supplier-level lead-time average and sample standard deviation $\sigma_{\text{LT}}$ analysis) and is linked to active inventory snapshots and replenishment alerts.
6. **`ALERT_EXECUTION_LOG` (Standalone Operational Audit Table):**  
   Logs batch runs of `SP_GENERATE_STOCK_ALERTS` by `SNAPSHOT_DATE` without strict cascade coupling so failed runs remain preserved even if transaction rows roll back.

---

## F. Entity-Relationship (ER) Diagram (Mermaid ER Syntax)

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SALES : "date_id"
    DIM_DATE ||--o{ FACT_INVENTORY : "snapshot_date"
    DIM_DATE ||--o{ FACT_PURCHASE_ORDERS : "order_date"
    DIM_DATE ||--o{ INVENTORY_ALERTS : "snapshot_date"

    DIM_PRODUCT ||--o{ BRIDGE_PRODUCT_SUPPLIER : "product_id"
    DIM_SUPPLIER ||--o{ BRIDGE_PRODUCT_SUPPLIER : "supplier_id"

    DIM_PRODUCT ||--o{ FACT_SALES : "product_id"
    DIM_WAREHOUSE ||--o{ FACT_SALES : "warehouse_id"

    DIM_PRODUCT ||--o{ FACT_INVENTORY : "product_id"
    DIM_WAREHOUSE ||--o{ FACT_INVENTORY : "warehouse_id"
    DIM_SUPPLIER ||--o{ FACT_INVENTORY : "supplier_id"

    DIM_PRODUCT ||--o{ FACT_PURCHASE_ORDERS : "product_id"
    DIM_WAREHOUSE ||--o{ FACT_PURCHASE_ORDERS : "warehouse_id"
    DIM_SUPPLIER ||--o{ FACT_PURCHASE_ORDERS : "supplier_id"

    DIM_PRODUCT ||--o{ INVENTORY_ALERTS : "product_id"
    DIM_WAREHOUSE ||--o{ INVENTORY_ALERTS : "warehouse_id"
    DIM_SUPPLIER ||--o{ INVENTORY_ALERTS : "supplier_id"

    DIM_DATE {
        NUMBER date_id PK
        DATE full_date UK
        NUMBER year_num
        NUMBER quarter_num
        NUMBER month_num
        VARCHAR2 month_name
        NUMBER week_of_year
        VARCHAR2 day_of_week
    }

    DIM_PRODUCT {
        VARCHAR2 product_id PK
        VARCHAR2 product_name
        VARCHAR2 category
        VARCHAR2 sub_category
        NUMBER unit_price
        VARCHAR2 data_source
        NUMBER is_synthetic
    }

    DIM_WAREHOUSE {
        VARCHAR2 warehouse_id PK
        VARCHAR2 warehouse_name
        VARCHAR2 mapped_store_id
        VARCHAR2 city
        VARCHAR2 region
        NUMBER capacity_units
        VARCHAR2 data_source
        NUMBER is_synthetic
    }

    DIM_SUPPLIER {
        VARCHAR2 supplier_id PK
        VARCHAR2 supplier_name
        NUMBER contract_lead_time_days
        VARCHAR2 reliability_tier
        NUMBER on_time_rate_pct
        VARCHAR2 data_source
        NUMBER is_synthetic
    }

    BRIDGE_PRODUCT_SUPPLIER {
        VARCHAR2 product_id PK,FK
        VARCHAR2 supplier_id PK,FK
        NUMBER is_primary_supplier
        VARCHAR2 data_source
        NUMBER is_synthetic
    }

    FACT_SALES {
        NUMBER sale_id PK
        NUMBER date_id FK
        DATE sale_date
        VARCHAR2 store_id
        VARCHAR2 product_id FK
        VARCHAR2 warehouse_id FK
        NUMBER units_sold
        NUMBER units_ordered
        NUMBER unit_price
        NUMBER sales_amount
        VARCHAR2 zero_sales_flag
        VARCHAR2 data_source
        NUMBER warehouse_is_synthetic
        NUMBER is_synthetic
    }

    FACT_INVENTORY {
        VARCHAR2 inventory_id PK
        DATE snapshot_date FK
        VARCHAR2 product_id FK
        VARCHAR2 warehouse_id FK
        VARCHAR2 supplier_id FK
        NUMBER raw_stock_on_hand
        NUMBER cleaned_stock_on_hand
        NUMBER on_order_qty
        VARCHAR2 anomaly_flag
        VARCHAR2 data_source
        NUMBER is_synthetic
    }

    FACT_PURCHASE_ORDERS {
        VARCHAR2 po_id PK
        VARCHAR2 product_id FK
        VARCHAR2 supplier_id FK
        VARCHAR2 warehouse_id FK
        DATE order_date FK
        DATE receipt_date
        NUMBER ordered_qty
        NUMBER actual_lead_time_days
        VARCHAR2 data_source
        NUMBER is_synthetic
    }

    INVENTORY_ALERTS {
        NUMBER alert_id PK
        DATE snapshot_date FK
        VARCHAR2 product_id FK
        VARCHAR2 warehouse_id FK
        VARCHAR2 supplier_id FK
        NUMBER current_stock
        NUMBER on_order_qty
        NUMBER add_4dp
        NUMBER ss_4dp
        NUMBER rop_4dp
        NUMBER stock_cover_days
        VARCHAR2 alert_type
        NUMBER recommended_order_qty
        VARCHAR2 alert_status
        TIMESTAMP generated_at
    }

    ALERT_EXECUTION_LOG {
        NUMBER log_id PK
        TIMESTAMP run_timestamp
        DATE snapshot_date
        NUMBER rows_merged
        VARCHAR2 run_status
        VARCHAR2 error_message
    }
```

---

## G. Normalization Explanation (1NF $\rightarrow$ 2NF $\rightarrow$ 3NF)

1. **First Normal Form (1NF — Atomic Values & Unique Keys):**  
   Every table defines an explicit Primary Key (`DATE_ID`, `PRODUCT_ID`, `WAREHOUSE_ID`, `SUPPLIER_ID`, `(PRODUCT_ID, SUPPLIER_ID)`, `SALE_ID`, `INVENTORY_ID`, `PO_ID`, `ALERT_ID`, `LOG_ID`), and every column holds a single atomic scalar value with no repeating groups or comma-separated lists.
2. **Second Normal Form (2NF — Elimination of Partial Dependencies):**  
   In tables with composite candidate or primary keys—specifically `BRIDGE_PRODUCT_SUPPLIER` `(PRODUCT_ID, SUPPLIER_ID)` and `FACT_INVENTORY` `(PRODUCT_ID, WAREHOUSE_ID, SNAPSHOT_DATE)`—every non-key attribute depends on the **entire** key. Attributes that depend only on `PRODUCT_ID` (such as `CATEGORY`) or only on `SUPPLIER_ID` (such as `RELIABILITY_TIER`) are separated into `DIM_PRODUCT` and `DIM_SUPPLIER`.
3. **Third Normal Form (3NF — Elimination of Transitive Dependencies):**  
   Non-key attributes do not depend on other non-key attributes:
   * `WAREHOUSE_NAME`, `CITY`, `REGION`, and `CAPACITY_UNITS` depend solely on `WAREHOUSE_ID` in `DIM_WAREHOUSE`, rather than being repeated transitively via `STORE_ID` inside `FACT_SALES`.
   * Calendar hierarchy attributes (`YEAR_NUM`, `QUARTER_NUM`, `MONTH_NAME`, `WEEK_OF_YEAR`) depend solely on `DATE_ID` / `FULL_DATE` in `DIM_DATE`.
   * Derived inventory KPIs (`ADD`, $\sigma_D$, `SS`, `ROP`, `STOCK_COVER_DAYS`) are **not** stored redundantly inside `FACT_INVENTORY`; instead, they are computed dynamically in Oracle SQL views (`04_views.sql`) so base inventory balances stay free of update anomalies.

---

## H. Oracle-Specific Considerations

1. **Oracle Data Types & Precision (`NUMBER` vs. `VARCHAR2` vs. `DATE`):**
   * Use `VARCHAR2(n)` instead of non-standard `TEXT` or `STRING`, and `NUMBER(p,s)` instead of `INT` or `FLOAT` so Oracle enforces exact fixed-point decimal arithmetic (`NUMBER(14,4)` for `ADD`, `SS`, and `ROP`).
   * Use `GENERATED ALWAYS AS IDENTITY` (supported natively in Oracle 12c / 21c / 23ai Free) for surrogate keys (`SALE_ID`, `ALERT_ID`, `LOG_ID`) rather than manual sequence triggers.
2. **Date Arithmetic & `TRUNC()` Hygiene (`BR01`, `BR04`):**
   * Oracle `DATE` values include hours, minutes, and seconds. Subtracting two `DATE` columns (`RECEIPT_DATE - ORDER_DATE`) yields fractional days unless truncated; therefore, all date comparisons and day-span formulas will use `TRUNC(RECEIPT_DATE) - TRUNC(ORDER_DATE)` and `(TRUNC(MAX(SALE_DATE)) - TRUNC(MIN(SALE_DATE))) + 1`.
3. **Sample Standard Deviation & Zero-Division Safety (`BR03`, `BR04`, `BR07`):**
   * Use Oracle's built-in `STDDEV_SAMP(...)` (which divides by $N - 1$ and automatically returns `NULL` when $N < 2$, satisfying `FR10` and `AC04` without divide-by-zero errors).
   * Wrap Stock Cover division in `CASE WHEN add_4dp > 0 THEN ROUND(cleaned_stock_on_hand / add_4dp, 2) ELSE NULL END` (or `NULLIF(add_4dp, 0)`) to prevent `ORA-01476: divisor is equal to zero`.
4. **Conventional-Path Data Loading (`AC05`, `AC07`):**
   * When loading cleaned CSVs via SQL\*Loader (`02_load_data.sql` / `.ctl` files), use **conventional-path loading** (`DIRECT=FALSE`) so Oracle actively enforces all `PRIMARY KEY`, `FOREIGN KEY`, and named `CHECK` constraints during ingestion and writes any invalid rows to `.bad` files.
5. **Idempotent PL/SQL `MERGE` & Autonomous Error Logging (`FR15`, `AC08`):**
   * `SP_GENERATE_STOCK_ALERTS` will use an Oracle `MERGE INTO INVENTORY_ALERTS` keyed on the unique constraint `UQ_ALERT_SKU_WH_SNAP (PRODUCT_ID, WAREHOUSE_ID, SNAPSHOT_DATE)` so re-running the procedure on the same snapshot updates existing rows without creating duplicates.
   * Exception handling will execute `ROLLBACK`, record the failure in `ALERT_EXECUTION_LOG` (via an autonomous transaction helper or post-rollback insert), and re-raise via `RAISE_APPLICATION_ERROR(-20001, ...)`.
6. **Indexing Strategy for Query & View Performance (`NFR06`):**
   * Create B-tree indexes on foreign-key columns in large fact tables (`IDX_SALES_PROD_WH_DATE` on `FACT_SALES(PRODUCT_ID, WAREHOUSE_ID, SALE_DATE)`, `IDX_INV_SNAP_PROD_WH` on `FACT_INVENTORY(SNAPSHOT_DATE, PRODUCT_ID, WAREHOUSE_ID)`, and `IDX_PO_PROD_SUP` on `FACT_PURCHASE_ORDERS(PRODUCT_ID, SUPPLIER_ID)`) so analytical views and PL/SQL alert runs execute well within the 10-second target.

---

**Ready for Your Approval:** Please review this database design (`P7_Database_Design.md`) and confirm if you approve proceeding to **Phase 8 (Oracle SQL DDL, Data Loading, Analytical Queries, Views, and PL/SQL Stock-Alert Procedure scripts)**.
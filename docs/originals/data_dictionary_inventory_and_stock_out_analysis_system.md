# Data Dictionary — Inventory and Stock-Out Analysis System

**Document ID:** Artifact #04 (`docs/04_data_dictionary.md`)  
**Project:** Inventory and Stock-Out Analysis System  
**Academic Context:** B.Tech Second-Year Data Analytics Project (CSE — Data Science)  
**Baseline Alignment:** SRS v2.0 (`SRS_Final_v2`), P4–P6 Cleaned CSVs, and P7 Oracle Database Design  

---

## 1. Global Data Governance & Standards

* **Naming Convention:** All CSV headers use `lower_snake_case` and map 1:1 to Oracle Database `UPPER_SNAKE_CASE` column identifiers.
* **Precision Standard (`NFR01`):** Calculated rates and replenishment thresholds (`ADD`, $\sigma_D$, `SS`, `ROP`, `Stock_Cover`) are computed at full floating-point precision, persisted to **4 decimal places** (`%.4f` in CSVs; `NUMBER(14,4)` in Oracle), and rounded to 2 decimal places only for visual presentation.
* **Sample Variance Convention (`BR03`, `BR04`):** Daily demand standard deviation ($\sigma_D$) and lead-time standard deviation ($\sigma_{\text{LT}}$) strictly use **sample standard deviation** ($N - 1$ denominator): `ddof=1` in Python, `STDDEV_SAMP` in Oracle SQL, and `STDEV.S` in Power BI DAX (returning `NULL` when $N < 2$).
* **Provenance Classifications:**
  * **Original (Kaggle):** Fields sourced directly from the unmodified Kaggle file (`data/raw/retail_store_inventory.csv`).
  * **Synthetic (`seed=42`):** Fields generated deterministically by `src/01_generate_data.py` (`is_synthetic = 1`).
  * **Derived:** Fields calculated during Python cleaning (`src/02_clean_and_kpis.py`), Oracle SQL views, or Oracle PL/SQL alert execution.

---

## 2. Raw Kaggle Input Dataset (`data/raw/retail_store_inventory.csv`)

* **Archive:** `archive (6).zip` (preserved unaltered; `73,100` rows × `15` columns; date span `2022-01-01` to `2024-01-01`)
* **SHA-256 Checksum:** `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468`

| Raw Column Name | Pandas Dtype | Oracle Equivalent | Nulls | Description & Constraints | Example Value |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `Date` | `object` | `DATE` | 0 | Daily retail observation date (`YYYY-MM-DD`) | `2022-01-01` |
| `Store ID` | `object` | `VARCHAR2(20)` | 0 | Retail store identifier (`S001`–`S005`) | `S001` |
| `Product ID` | `object` | `VARCHAR2(30)` | 0 | Unique product SKU code (`P0001`–`P0020`) | `P0001` |
| `Category` | `object` | `VARCHAR2(80)` | 0 | Product category (`Groceries`, `Toys`, `Electronics`, `Clothing`, `Furniture`) | `Groceries` |
| `Region` | `object` | `VARCHAR2(50)` | 0 | Geographic region (`North`, `South`, `East`, `West`) | `North` |
| `Inventory Level` | `int64` | `NUMBER(12,2)` | 0 | Source dataset store inventory count (`units`) | `231` |
| `Units Sold` | `int64` | `NUMBER(12,2)` | 0 | Daily units sold (`units`; includes `360` zero-sale rows) | `127` |
| `Units Ordered` | `int64` | `NUMBER(12,2)` | 0 | Daily replenishment units ordered (`units`) | `55` |
| `Demand Forecast` | `float64` | `NUMBER(14,4)` | 0 | Pre-existing forecast value in source CSV (`units`) | `135.47` |
| `Price` | `float64` | `NUMBER(12,2)` | 0 | Selling price per unit | `33.50` |
| `Discount` | `int64` | `NUMBER(6,2)` | 0 | Discount percentage applied | `20` |
| `Weather Condition` | `object` | `VARCHAR2(30)` | 0 | Weather label (`Rainy`, `Sunny`, `Cloudy`, `Snowy`) | `Rainy` |
| `Holiday/Promotion` | `int64` | `NUMBER(1)` | 0 | Binary holiday/promotion flag (`0` or `1`) | `0` |
| `Competitor Pricing` | `float64` | `NUMBER(12,2)` | 0 | Competitor price per unit | `29.69` |
| `Seasonality` | `object` | `VARCHAR2(30)` | 0 | Season label (`Spring`, `Summer`, `Autumn`, `Winter`) | `Autumn` |

---

## 3. Cleaned CSV Datasets (`data/cleaned/*.csv`)

### 3.1 `data/cleaned/sales_cleaned.csv` (`73,100` rows × `15` columns)

| Column Name | CSV Format | Oracle Type | Provenance | Constraints & Business Rules |
| :--- | :--- | :--- | :--- | :--- |
| `sale_date` | `YYYY-MM-DD` | `DATE` | Original (Kaggle) | `NOT NULL`; inclusive range `2022-01-01` to `2024-01-01` (`731` days) |
| `store_id` | `STRING` | `VARCHAR2(20)` | Original (Kaggle) | `NOT NULL`; values `S001`–`S005` |
| `warehouse_id` | `STRING` | `VARCHAR2(30)` | Synthetic FK | `NOT NULL`; FK $\rightarrow$ `DIM_WAREHOUSE(WAREHOUSE_ID)` (`WH001`–`WH020`) |
| `product_id` | `STRING` | `VARCHAR2(30)` | Original (Kaggle) | `NOT NULL`; FK $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)` (`P0001`–`P0020`) |
| `category` | `STRING` | `VARCHAR2(80)` | Original (Kaggle) | `NOT NULL`; standardized category string |
| `region` | `STRING` | `VARCHAR2(50)` | Original (Kaggle) | `NOT NULL`; region name (`North`, `South`, `East`, `West`) |
| `units_sold` | `%.4f` | `NUMBER(12,2)` | Original (Kaggle) | `NOT NULL`; `CHECK (units_sold >= 0)` |
| `units_ordered` | `%.4f` | `NUMBER(12,2)` | Original (Kaggle) | `NOT NULL`; `CHECK (units_ordered >= 0)` |
| `inventory_level` | `%.4f` | `NUMBER(12,2)` | Original (Kaggle) | `NOT NULL`; source inventory level retained for reference |
| `unit_price` | `%.4f` | `NUMBER(12,2)` | Original (Kaggle) | `NOT NULL`; `CHECK (unit_price > 0)` |
| `sales_amount` | `%.4f` | `NUMBER(14,2)` | Derived | `NOT NULL`; `units_sold * unit_price` (`>= 0`) |
| `zero_sales_flag` | `STRING` | `VARCHAR2(20)` | Derived | `'ZERO_SALES'` when `units_sold = 0`, else `'HAS_SALES'` |
| `data_source` | `STRING` | `VARCHAR2(30)` | Metadata | `'KAGGLE_WITH_SYNTH_WH'` |
| `warehouse_is_synthetic` | `INTEGER` | `NUMBER(1)` | Metadata | `1` (indicates `warehouse_id` was synthetically mapped) |
| `is_synthetic` | `INTEGER` | `NUMBER(1)` | Metadata | `0` (core sales record originates from Kaggle) |

### 3.2 `data/cleaned/warehouses_cleaned.csv` (`20` rows × `8` columns)

| Column Name | CSV Format | Oracle Type | Provenance | Constraints & Business Rules |
| :--- | :--- | :--- | :--- | :--- |
| `warehouse_id` | `STRING` | `VARCHAR2(30)` | Synthetic (`seed=42`) | `PRIMARY KEY` (`WH001`–`WH020`) |
| `warehouse_name` | `STRING` | `VARCHAR2(100)` | Synthetic (`seed=42`) | `NOT NULL`; descriptive warehouse name |
| `mapped_store_id` | `STRING` | `VARCHAR2(20)` | Synthetic Link | `NOT NULL`; mapped Kaggle `Store ID` |
| `region` | `STRING` | `VARCHAR2(50)` | Original / Link | `NOT NULL`; geographic region |
| `city` | `STRING` | `VARCHAR2(80)` | Synthetic (`seed=42`) | `NOT NULL`; assigned warehouse city |
| `storage_capacity_units` | `INTEGER` | `NUMBER(12,2)` | Synthetic (`seed=42`) | `NOT NULL`; `CHECK (storage_capacity_units > 0)` |
| `data_source` | `STRING` | `VARCHAR2(30)` | Metadata | `'SYNTHETIC'` |
| `is_synthetic` | `INTEGER` | `NUMBER(1)` | Metadata | `1` (`CHECK (is_synthetic IN (0, 1))`) |

### 3.3 `data/cleaned/suppliers_cleaned.csv` (`8` rows × `8` columns)

| Column Name | CSV Format | Oracle Type | Provenance | Constraints & Business Rules |
| :--- | :--- | :--- | :--- | :--- |
| `supplier_id` | `STRING` | `VARCHAR2(30)` | Synthetic (`seed=42`) | `PRIMARY KEY` (`SUP001`–`SUP008`) |
| `supplier_name` | `STRING` | `VARCHAR2(120)` | Synthetic (`seed=42`) | `NOT NULL`; vendor display name |
| `reliability_tier` | `STRING` | `VARCHAR2(30)` | Synthetic (`seed=42`) | `IN ('TIER_1_HIGH', 'TIER_2_MEDIUM', 'TIER_3_VARIABLE')` |
| `base_lead_time_days` | `INTEGER` | `NUMBER(6,2)` | Synthetic (`seed=42`) | `NOT NULL`; `CHECK (base_lead_time_days > 0)` (`days`) |
| `lead_time_std_days` | `%.4f` | `NUMBER(10,4)` | Synthetic (`seed=42`) | `NOT NULL`; baseline lead-time dispersion (`days`) |
| `on_time_rate_pct` | `%.4f` | `NUMBER(5,2)` | Synthetic (`seed=42`) | `CHECK (on_time_rate_pct BETWEEN 0 AND 100)` |
| `data_source` | `STRING` | `VARCHAR2(30)` | Metadata | `'SYNTHETIC'` |
| `is_synthetic` | `INTEGER` | `NUMBER(1)` | Metadata | `1` (`CHECK (is_synthetic IN (0, 1))`) |

### 3.4 `data/cleaned/purchase_orders_cleaned.csv` (`71` rows × `12` columns)

| Column Name | CSV Format | Oracle Type | Provenance | Constraints & Business Rules |
| :--- | :--- | :--- | :--- | :--- |
| `po_id` | `STRING` | `VARCHAR2(40)` | Synthetic (`seed=42`) | `PRIMARY KEY` (`PO00001`+; `PO00003` quarantined) |
| `product_id` | `STRING` | `VARCHAR2(30)` | Synthetic FK | `NOT NULL`; FK $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)` |
| `supplier_id` | `STRING` | `VARCHAR2(30)` | Synthetic FK | `NOT NULL`; FK $\rightarrow$ `DIM_SUPPLIER(SUPPLIER_ID)` |
| `warehouse_id` | `STRING` | `VARCHAR2(30)` | Synthetic FK | `NOT NULL`; FK $\rightarrow$ `DIM_WAREHOUSE(WAREHOUSE_ID)` |
| `order_date` | `YYYY-MM-DD` | `DATE` | Synthetic (`seed=42`) | `NOT NULL`; FK $\rightarrow$ `DIM_DATE(FULL_DATE)` |
| `receipt_date` | `YYYY-MM-DD` | `DATE` | Synthetic (`seed=42`) | `NOT NULL`; `CHECK (receipt_date >= order_date)` |
| `ordered_qty` | `INTEGER` | `NUMBER(12,2)` | Synthetic (`seed=42`) | `NOT NULL`; `CHECK (ordered_qty > 0)` (`units`) |
| `lead_time_days` | `INTEGER` | `NUMBER(8,2)` | Synthetic (`seed=42`) | `NOT NULL`; `CHECK (lead_time_days >= 0)` (`days`) |
| `injected_issue_note` | `STRING` | `VARCHAR2(100)` | Audit Metadata | Generation edge-case note (`'NONE'` in cleaned rows) |
| `data_source` | `STRING` | `VARCHAR2(30)` | Metadata | `'SYNTHETIC'` |
| `is_synthetic` | `INTEGER` | `NUMBER(1)` | Metadata | `1` |
| `actual_lead_time_days` | `%.4f` | `NUMBER(8,2)` | Derived | `TRUNC(receipt_date) - TRUNC(order_date)` (`days`) |

### 3.5 `data/cleaned/inventory_kpis_cleaned.csv` (`400` rows × `23` columns)

| Column Name | CSV Format | Oracle Type | Provenance | Constraints & Formula / Rule |
| :--- | :--- | :--- | :--- | :--- |
| `inventory_id` | `STRING` | `VARCHAR2(40)` | Synthetic (`seed=42`) | `PRIMARY KEY` (`INV00001`–`INV00400`) |
| `snapshot_date` | `YYYY-MM-DD` | `DATE` | Synthetic (`seed=42`) | `NOT NULL`; `2024-01-01`; FK $\rightarrow$ `DIM_DATE(FULL_DATE)` |
| `product_id` | `STRING` | `VARCHAR2(30)` | Synthetic FK | `NOT NULL`; FK $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)` |
| `warehouse_id` | `STRING` | `VARCHAR2(30)` | Synthetic FK | `NOT NULL`; FK $\rightarrow$ `DIM_WAREHOUSE(WAREHOUSE_ID)` |
| `supplier_id` | `STRING` | `VARCHAR2(30)` | Synthetic FK | `NOT NULL`; FK $\rightarrow$ `DIM_SUPPLIER(SUPPLIER_ID)` |
| `raw_stock_on_hand` | `%.4f` | `NUMBER(12,2)` | Synthetic Audit | Unclamped stock balance preserved for audit (`INV00001 = -18`) |
| `cleaned_stock_on_hand` | `%.4f` | `NUMBER(12,2)` | Derived (Cleaning) | `GREATEST(raw_stock_on_hand, 0)` (`CHECK >= 0`, `units`) |
| `on_order_qty` | `%.4f` | `NUMBER(12,2)` | Synthetic (`seed=42`) | Open inbound PO quantity (`CHECK >= 0`, `units`) |
| `anomaly_flag` | `STRING` | `VARCHAR2(50)` | Derived (Cleaning) | `'NONE'`, `'NEGATIVE_STOCK_CLAMPED'`, or `'MISSING_SAFETY_STOCK_RECOMPUTED'` |
| `observation_days_t` | `INTEGER` | `NUMBER(10)` | Derived (`BR01`) | Inclusive sales calendar span (`731` `days`) |
| `po_count_n` | `INTEGER` | `NUMBER(10)` | Derived (`BR04`) | Valid historical PO count $N$ for `(product_id, supplier_id)` |
| `avg_daily_demand` | `%.4f` | `NUMBER(14,4)` | Derived (`BR02`) | $\text{ADD} = \sum \text{Units\_Sold} / T_{\text{days}}$ (`units/day`) |
| `demand_std_dev_sample` | `%.4f` | `NUMBER(14,4)` | Derived (`BR03`) | Sample std dev $\sigma_D$ (`ddof=1` / `STDDEV_SAMP` / `STDEV.S`) |
| `lead_time_days` | `%.4f` | `NUMBER(14,4)` | Derived (`BR04`) | Mean actual PO lead time `LT` (`days`) or supplier fallback |
| `lead_time_std_dev_sample` | `%.4f` | `NUMBER(14,4)` | Derived (`BR04`) | Sample std dev $\sigma_{\text{LT}}$ (`ddof=1`); `NULL` when $N < 2$ |
| `safety_stock` | `%.4f` | `NUMBER(14,4)` | Derived (`BR05`) | $\text{SS} = 1.65 \times \sigma_D \times \sqrt{\text{LT}}$ (`units`, fixed-LT assumption) |
| `reorder_point` | `%.4f` | `NUMBER(14,4)` | Derived (`BR06`) | $\text{ROP} = (\text{ADD} \times \text{LT}) + \text{SS}$ (`units`) |
| `stock_cover_days` | `%.4f` | `NUMBER(12,2)` | Derived (`BR07`) | $\text{SC} = \text{cleaned\_stock\_on\_hand} / \text{ADD}$ (`days`); `NULL` if $\text{ADD} = 0$ |
| `alert_status` | `STRING` | `VARCHAR2(30)` | Derived (`BR08`) | `NO_DEMAND` $\rightarrow$ `CRITICAL_ZERO_STOCK` $\rightarrow$ `WARNING_BELOW_ROP` $\rightarrow$ `HEALTHY` |
| `alert_severity` | `STRING` | `VARCHAR2(20)` | Derived (`BR08`) | `INFO`, `CRITICAL`, `WARNING`, or `NONE` |
| `recommended_order_qty` | `%.4f` | `NUMBER(12,2)` | Derived (`BR09`) | $\lceil \max(0, (\text{ROP} + 7 \cdot \text{ADD}) - (\text{Stock} + \text{On\_Order})) \rceil$ for alert items; `0` otherwise |
| `data_source` | `STRING` | `VARCHAR2(30)` | Metadata | `'HYBRID_KAGGLE_SYNTHETIC'` |
| `is_synthetic` | `INTEGER` | `NUMBER(1)` | Metadata | `1` |

---

## 4. Quarantine & Audit Logs

### 4.1 `data/quarantine/quarantined_records.csv`

| Column Name | CSV Format | Provenance | Description |
| :--- | :--- | :--- | :--- |
| `source_dataset` | `STRING` | Audit | Origin file where invalid record was detected (e.g., `purchase_orders.csv`) |
| `record_key` | `STRING` | Audit | Natural/primary key of quarantined record (e.g., `PO00003`) |
| `quarantine_reason` | `STRING` | Audit | Explicit validation rule failed (e.g., `INVALID_PO_DATES_OR_QTY: receipt_date < order_date or qty <= 0`) |

---

## 5. Additional Oracle-Only Dimensional, Bridge & Operational Tables (`P7_Database_Design.md`)

| Oracle Table | Column Name | Oracle Data Type | Constraints & Description |
| :--- | :--- | :--- | :--- |
| **`DIM_DATE`** | `DATE_ID` | `NUMBER(8)` | `PK_DIM_DATE`; `YYYYMMDD` integer surrogate key |
| **`DIM_DATE`** | `FULL_DATE` | `DATE` | `UQ_DIM_DATE_FULL`, `NOT NULL`; calendar date |
| **`DIM_DATE`** | `YEAR_NUM`, `QUARTER_NUM`, `MONTH_NUM`, `MONTH_NAME`, `WEEK_OF_YEAR`, `DAY_OF_WEEK` | `NUMBER` / `VARCHAR2` | Standard calendar hierarchy attributes (`NOT NULL`) |
| **`BRIDGE_PRODUCT_SUPPLIER`** | `PRODUCT_ID`, `SUPPLIER_ID` | `VARCHAR2(30)` | Composite PK `(PRODUCT_ID, SUPPLIER_ID)` + FKs to `DIM_PRODUCT` & `DIM_SUPPLIER` |
| **`BRIDGE_PRODUCT_SUPPLIER`** | `IS_PRIMARY_SUPPLIER` | `NUMBER(1)` | `CHK_BPS_PRIMARY IN (0, 1)` |
| **`INVENTORY_ALERTS`** | `ALERT_ID` | `NUMBER GENERATED ALWAYS AS IDENTITY` | `PK_INVENTORY_ALERTS` |
| **`INVENTORY_ALERTS`** | `SNAPSHOT_DATE`, `PRODUCT_ID`, `WAREHOUSE_ID`, `SUPPLIER_ID` | `DATE` / `VARCHAR2(30)` | Foreign keys + unique key `UQ_ALERT_SKU_WH_SNAP (PRODUCT_ID, WAREHOUSE_ID, SNAPSHOT_DATE)` |
| **`INVENTORY_ALERTS`** | `ADD_4DP`, `SS_4DP`, `ROP_4DP` | `NUMBER(14,4)` | High-precision KPI thresholds persisted at alert generation |
| **`INVENTORY_ALERTS`** | `ALERT_TYPE` | `VARCHAR2(30)` | `CHK_ALERT_TYPE IN ('CRITICAL_ZERO_STOCK', 'WARNING_BELOW_ROP')` |
| **`INVENTORY_ALERTS`** | `ALERT_STATUS` | `VARCHAR2(20)` | `CHK_ALERT_STATUS IN ('OPEN', 'ACKNOWLEDGED', 'RESOLVED')` |
| **`INVENTORY_ALERTS`** | `GENERATED_AT` | `TIMESTAMP` | `SYSTIMESTAMP` when inserted or merged by `SP_GENERATE_STOCK_ALERTS` |
| **`ALERT_EXECUTION_LOG`** | `LOG_ID` | `NUMBER GENERATED ALWAYS AS IDENTITY` | `PK_ALERT_EXEC_LOG` |
| **`ALERT_EXECUTION_LOG`** | `RUN_TIMESTAMP`, `SNAPSHOT_DATE`, `ROWS_MERGED`, `RUN_STATUS`, `ERROR_MESSAGE` | `TIMESTAMP` / `DATE` / `NUMBER` / `VARCHAR2` | Tracks execution count, `'SUCCESS'`/`'FAILED'` status, and Oracle `SQLERRM` |
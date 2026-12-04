# Software Requirements Specification (SRS)
## Project: Inventory and Stock-Out Analysis System

**Document Version:** 2.0 (Finalized Baseline)  
**Date:** November 27, 2026  
**Author:** Student Developer (B.Tech Second-Year CSE — Data Science)  
**Approval Status:** Approved for Implementation (Phase 4 onward)  
**Domain:** Operations, IT, and Supply Chain Management  
**Mandatory Technology Stack:** Python (`pandas`, `numpy`, `matplotlib`, `seaborn`), Oracle SQL, Oracle PL/SQL, Microsoft Power BI Desktop, Git/GitHub  

---

## Revision History

| Version | Date | Author | Summary of Changes & Contradictions Resolved |
| :--- | :--- | :--- | :--- |
| **1.0** | Nov 2026 | Student Developer | Initial IEEE-style SRS draft establishing project scope, functional/non-functional requirements, preliminary schema, KPI rules, and acceptance criteria. |
| **2.0** | Nov 27, 2026 | Student Developer | **Comprehensive revision resolving all review findings:**<br>1. **Safety Stock Formula Locked:** Fixed $\text{SS} = Z \times \sigma_D \times \sqrt{\text{LT}}$ with $Z = 1.65$, sample standard deviation (`ddof=1` in Python, `STDDEV_SAMP` in Oracle, `STDEV.S` in Power BI), fixed-lead-time assumption explicitly stated, and fallback rule defined when observation count $N < 2$.<br>2. **Precision Standard:** Mandated at least 4 decimal places (`NUMBER(14,4)`) for $\text{ADD}$, $\text{SS}$, and $\text{ROP}$ during storage/calculation, rounding to 2 decimal places only at display.<br>3. **Alert Logic & Severities Unified:** Standardized exact precedence order (`NO_DEMAND` $\rightarrow$ `CRITICAL_ZERO_STOCK` $\rightarrow$ `WARNING_BELOW_ROP` $\rightarrow$ `HEALTHY`) across `FR12`, `FR16`, `BR07`, `INVENTORY_ALERTS`, and `AC08`; clarified `NO_DEMAND` is informational only and excluded from critical stock-out alerts.<br>4. **Data Quality & Quarantine Formalized:** Added explicit `data/quarantine/` CSV output, per-column cleaning rules, duplicate handling, negative/zero price & quantity rules, `.gitignore` + SHA-256 checksum rule for licenced Kaggle files, and consistent `data_source` + `is_synthetic` provenance columns.<br>5. **Schema & Naming Unified:** Added `DIM_DATE` and `BRIDGE_PRODUCT_SUPPLIER`; added `warehouse_id` to `FACT_LEAD_TIME`; reconciled `on_order_qty` and column names across Sections 5, 7, and 11; named all `CHECK` constraints.<br>6. **Power BI Snapshot/Import Workflow Defined:** Specified Windows-only Power BI Desktop using **Import mode** over cleaned CSV exports generated from Oracle views; removed unverified live-connection/published-link assumptions.<br>7. **Acceptance Criteria & Deliverables Reconciled:** Expanded ACs (`AC01`–`AC12`) to cover every FR/NFR, added `MINUS` cross-validation and edge-case tests ($N < 2$, zero demand, missing values), added a Traceability Matrix, and reconciled the deliverables checklist to an exact 20-item count. |

---

## 1. Introduction and Purpose

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the finalized, unambiguous functional, non-functional, data, architectural, and verification requirements for the **Inventory and Stock-Out Analysis System**. It serves as the single authoritative technical baseline for implementation, testing, and academic evaluation of this B.Tech second-year CSE (Data Science) project. All capabilities specified herein represent planned requirements to be built and tested; no execution metrics, dataset statistics, or test results are claimed prior to execution.

### 1.2 Document Conventions
* **Requirement Identifiers:**
  * `FR01`–`FR20`: Functional Requirements
  * `NFR01`–`NFR09`: Non-Functional Requirements
  * `BR01`–`BR09`: Business Rules and Mathematical Formulas
  * `AC01`–`AC12`: Measurable Acceptance Criteria
* **Modal Verbs:** *Shall* denotes a mandatory requirement; *should* denotes a recommended design practice; *may* denotes an optional capability.
* **Precision & Notation:** Formulas follow standard mathematical notation. Intermediate calculations and database storage for rate/threshold metrics ($\text{ADD}$, $\text{SS}$, $\text{ROP}$) shall retain at least **4 decimal places**, with rounding applied only in final presentation layers.

### 1.3 Glossary of Terms and Abbreviations
* **ADD (Average Daily Demand):** Mean number of units sold per calendar day across the defined analysis window (`units/day`).
* **DDL / DML:** Data Definition Language (`CREATE TABLE`, `ALTER TABLE`, `CREATE VIEW`) and Data Manipulation Language (`INSERT`, `UPDATE`, `MERGE`, `SELECT`) in Oracle SQL.
* **Import Mode (Power BI):** Power BI Desktop storage mode in which external CSV files exported from Oracle views are imported and cached inside the `.pbix` file as a static analytical snapshot.
* **LT (Lead Time):** Elapsed calendar days between purchase order placement and warehouse receipt (`days`).
* **PL/SQL:** Procedural Language extension to Oracle SQL used to implement stored procedures, exception handling, and automated stock-alert generation.
* **Quarantine File:** A dedicated CSV file (`data/quarantine/quarantined_records.csv`) storing invalid records removed from the active analytical dataset alongside rejection reasons, ensuring zero silent data deletion.
* **ROP (Reorder Point):** Inventory threshold (`units`) at or below which replenishment is triggered: $\text{ROP} = (\text{ADD} \times \text{LT}) + \text{SS}$.
* **SKU (Stock Keeping Unit):** Unique product identifier tracked across sales, inventory snapshots, and purchase orders.
* **Snapshot:** A point-in-time record of inventory balances (`snapshot_date`) or exported Oracle view CSV files used to refresh Power BI.
* **SS (Safety Stock):** Buffer stock (`units`) held to protect against demand variability during a fixed supplier lead time.
* **Stock Cover (SC):** Estimated number of days current available inventory will last at the current $\text{ADD}$ rate (`days`).

### 1.4 Intended Audience
* **Student Developer:** Primary engineer responsible for Python data preparation, Oracle SQL/PL/SQL development, Power BI dashboard creation, manual verification, and test execution.
* **Faculty Evaluators / Project Mentors:** Academic reviewers assessing requirement traceability, mathematical rigor, database constraints, cross-layer parity, and reproducibility.
* **Simulated Operations & Procurement Stakeholders:** Target end-users reviewing stock-out alerts, replenishment lists, and supplier lead-time reports.

### 1.5 Project Scope (In-Scope and Out-of-Scope)

#### In-Scope
1. Ingestion of one public Kaggle retail transaction/sales dataset (`Retail_Transaction_Dataset.csv` or verified equivalent) stored unmodified locally and verified via SHA-256 checksum.
2. Deterministic generation of synthetic supply-chain entities (warehouses, suppliers, product–supplier mappings, inventory snapshots, and purchase-order lead-time history) in Python using `seed = 42`.
3. Auditable data cleaning, validation, quarantine logging, and anomaly handling (missing values, negative stock, zero-sales items, duplicates, negative/zero quantities and prices) in Python.
4. Relational dimensional (star) schema implementation in Oracle Database (`Oracle SQL` and `Oracle PL/SQL`) with enforced `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, and named `CHECK` constraints.
5. Standardized computation of $\text{ADD}$, $\text{SS}$, $\text{ROP}$, Stock Cover, and alert statuses across Python and Oracle SQL views, plus an idempotent PL/SQL stored procedure populating `INVENTORY_ALERTS`.
6. Export of cleaned Oracle views to CSV files imported into Microsoft Power BI Desktop (`Import mode`) to create an interactive `.pbix` dashboard and exported PDF report.
7. Manual verification of $\text{ROP}$ and supporting metrics for 10 selected SKUs, plus execution of documented test cases and GitHub repository packaging.

#### Out-of-Scope
1. Live ERP, WMS, or POS transactional integrations or streaming data ingestion.
2. Direct live database connections or Power BI On-Premises Data Gateway / scheduled cloud refresh (unless explicitly implemented and documented later; baseline uses static CSV exports from Oracle views).
3. Automated purchase order transmission or financial payment processing with external suppliers.
4. Machine-learning/deep-learning demand forecasting models or multi-echelon warehouse transfer optimization.
5. Redistribution of proprietary/licenced raw Kaggle datasets in a public GitHub repository.

### 1.6 References
1. *Project Master Context: Inventory and Stock-Out Analysis* (B.Tech 2nd Year Data Analytics Project).
2. *Finalized Problem Statement, Objectives, Business Questions, Scope, and Success Criteria (P1)*.
3. *One-Page Project Synopsis: Inventory and Stock-Out Analysis (P2)*.
4. *Software Requirements Specification v1.0 (P3)* and *SRS Technical Review Report*.
5. ISO/IEC/IEEE 29148:2018 — *Systems and software engineering — Life cycle processes — Requirements engineering*.

---

## 2. Overall System Description

### 2.1 Product Perspective
The **Inventory and Stock-Out Analysis System** is a self-contained, batch-oriented analytical pipeline designed for a second-year B.Tech CSE (Data Science) curriculum. It bridges three decoupled processing layers:
1. **Python Ingestion, Synthetic Generation & Cleaning Layer:** Combines raw Kaggle transaction data with fixed-seed (`seed = 42`) synthetic supply-chain tables, quarantines invalid records, logs all cleaning transformations, computes baseline KPIs for cross-validation, and generates static exploratory plots.
2. **Oracle Database & PL/SQL Layer:** Persists validated dimensional and fact tables under strict relational constraints, computes standardized inventory KPIs via Oracle SQL views, runs a PL/SQL stored procedure to classify and store stock alerts, and exports curated view outputs to CSV.
3. **Power BI Presentation Layer:** Imports the Oracle-exported CSV files into Power BI Desktop (`Import mode`) to deliver interactive filtering, KPI summary cards, trend analysis, supplier lead-time comparisons, and a multi-page PDF export.

### 2.2 Product Functions Summary
* Preserve raw Kaggle data files intact and verify schema structure against `expected_schema.json`.
* Generate reproducible synthetic supply-chain datasets (`seed = 42`) with controlled edge-case anomalies for testing.
* Clean and validate datasets in Python without silent deletions, routing invalid records to a quarantine CSV and recording all counts in a structured log.
* Enforce relational integrity in Oracle Database via DDL constraints and load cleaned data via reproducible loading scripts.
* Calculate $\text{ADD}$, $\text{SS}$ ($Z = 1.65$, sample standard deviation), $\text{ROP}$, Stock Cover, and alert classifications identically across Python, Oracle SQL views, and Power BI DAX measures.
* Execute an Oracle PL/SQL stored procedure (`SP_GENERATE_STOCK_ALERTS`) to populate `INVENTORY_ALERTS`.
* Visualize insights in Matplotlib/Seaborn PNGs and a Power BI Desktop `.pbix` dashboard exported to PDF, backed by a 10-SKU manual calculation audit.

### 2.3 User Characteristics
* **Student Developer (B.Tech 2nd Year CSE — Data Science):** Possesses foundational skills in Python (`pandas`, `numpy`), relational database design, Oracle SQL/PL/SQL, and Power BI Desktop; requires clean modular scripts, explicit business rules, and deterministic test steps.
* **Inventory / Supply Chain Manager (Simulated Role):** Reviews stock-out alerts, reorder lists, and stock-cover days by warehouse and category to prioritize replenishment.
* **Procurement Analyst (Simulated Role):** Monitors supplier lead-time averages and variability across warehouses and products.
* **Faculty Evaluator:** Evaluates adherence to IEEE SRS standards, Oracle SQL/PL/SQL usage (no SQLite substitution), formula consistency, edge-case handling, and artifact completeness.

### 2.4 Operating Environment
* **Operating System:** Windows 10 / Windows 11 (required natively for Microsoft Power BI Desktop).
* **Python Environment:** Python 3.10 or 3.11 with pinned dependencies in `requirements.txt` (`pandas`, `numpy`, `matplotlib`, `seaborn`).
* **Database Environment:** **Oracle Database Express Edition (XE) 21c** (or **Oracle Database 23ai Free**) accessed via SQL*Plus / SQLcl / Oracle SQL Developer. SQLite, MySQL, or PostgreSQL shall not be used.
* **Business Intelligence Environment:** Microsoft Power BI Desktop (Windows) operating in **Import mode** using CSV snapshots exported from Oracle views.
* **Version Control:** Git CLI and GitHub repository.

### 2.5 Assumptions and Constraints

#### Assumptions
* **AS01 — Hybrid Data Strategy:** Historical product sales transactions originate from a public Kaggle retail dataset, while warehouse, supplier, inventory snapshot, and purchase-order lead-time tables are synthetically generated in Python using `seed = 42`.
* **AS02 — Fixed Lead-Time Safety Stock Model:** Safety Stock is modeled using $\text{SS} = Z \times \sigma_D \times \sqrt{\text{LT}}$ with $Z = 1.65$ (95% one-tailed service level), which explicitly **assumes a fixed (constant) supplier lead time** $\text{LT}$ per product–warehouse–supplier assignment during the safety-stock calculation, while historical lead-time variation ($\sigma_{\text{LT}}$) is analyzed descriptively in supplier performance reports.
* **AS03 — Standardized Units:** Demand rates ($\text{ADD}$, $\sigma_D$) are expressed in `units/day`, stock and reorder thresholds ($\text{Current\_Stock}$, $\text{SS}$, $\text{ROP}$) in `units`, and lead time ($\text{LT}$) and Stock Cover in `calendar days`.
* **AS04 — Snapshot/Import BI Workflow:** Power BI Desktop operates on static CSV exports generated from Oracle views rather than a live direct database connection.

#### Constraints
* **CO01 — Mandatory Technology Stack:** Only Python (`pandas`, `numpy`, `matplotlib`, `seaborn`), Oracle SQL, Oracle PL/SQL, Microsoft Power BI Desktop, and GitHub shall be used.
* **CO02 — Zero Silent Deletions & Quarantine Policy:** Invalid rows (such as unparseable dates, missing primary keys, or non-positive prices/quantities in sales) shall never be silently discarded; they shall be removed from the active cleaned dataset, written to `data/quarantine/quarantined_records.csv` with a `quarantine_reason`, and counted in `data/logs/cleaning.log`.
* **CO03 — Raw Data Preservation & Licence Compliance:** Original Kaggle source files in `data/raw/` shall never be modified or overwritten. Because Kaggle datasets may restrict public redistribution, `data/raw/*.csv` files shall be excluded from Git via `.gitignore`, accompanied by a documented download guide and SHA-256 checksum verification file.
* **CO04 — No Unverified Claims:** No synthetic test results, dataset statistics prior to profiling, or unimplemented live Power BI web deployment links shall be fabricated or claimed in documentation.

---

## 3. Functional Requirements

### 3.1 Dataset Importing & Synthetic Generation
* **FR01 — Raw Dataset Ingestion & Schema Verification:** The Python ingestion script (`src/ingest_and_validate_raw.py`) shall load raw Kaggle CSV files from `data/raw/` in read-only mode, verify SHA-256 checksums, and validate column names and expected data types against `config/expected_schema.json` before processing.
* **FR02 — Dataset Selection & Minimum Volume Baseline:** The selected Kaggle dataset shall contain at least `500` distinct SKUs (or product-store combinations), at least `6` months of daily transaction history, and mandatory fields for transaction date, product identifier, category, quantity sold, and unit price/sales amount.
* **FR03 — Deterministic Synthetic Supply-Chain Generation:** A Python script (`src/generate_synthetic_data.py`) initialized with `np.random.seed(42)` / `np.random.default_rng(42)` shall generate:
  1. `DIM_WAREHOUSE` (`5` regional warehouses) and deterministic assignment of `warehouse_id` to Kaggle sales transactions.
  2. `DIM_SUPPLIER` (`15` suppliers) and `BRIDGE_PRODUCT_SUPPLIER` mapping each SKU to a primary supplier.
  3. `FACT_INVENTORY` snapshots (`snapshot_date`) with realistic stock distributions and controlled test anomalies: approximately `5%` zero-stock (`stock_on_hand = 0`), `2%` negative raw stock (`raw_stock_on_hand < 0`), `3%` missing/null values in non-key attributes, and `5%` zero-sales SKUs (`ADD = 0`).
  4. `FACT_PURCHASE_ORDERS` (`3` to `8` historical orders per SKU–supplier pair, plus at least `5` edge-case SKUs having `N = 1` order) to test lead-time statistics.
* **FR04 — Explicit Provenance Tagging:** Every table and CSV file shall include standardized provenance columns: `data_source` (`'KAGGLE'` or `'SYNTHETIC'`) and `is_synthetic` (`0` for unmodified Kaggle attributes, `1` for synthetically generated records or synthetically assigned attributes such as `warehouse_id` on sales rows).

### 3.2 Data Cleaning, Validation & Audit Logging
* **FR05 — Per-Column Missing Value & Anomaly Cleaning Rules:** The cleaning script (`src/clean_and_transform.py`) shall apply deterministic, column-specific rules documented in Table 3.1 without silent deletion.

| Target Column(s) | Detected Anomaly | Deterministic Handling Rule | Destination & Flag |
| :--- | :--- | :--- | :--- |
| `sale_id`, `product_id`, `order_date` | `NULL` or unparseable date | Remove from cleaned dataset; write to `data/quarantine/quarantined_records.csv` | Quarantined (`MISSING_KEY_OR_DATE`) |
| `quantity_sold` | `<= 0` (returns/cancellations) or `NULL` | Remove from active demand calculation; write to `quarantined_records.csv` | Quarantined (`INVALID_SALES_QTY`) |
| `unit_price` | `<= 0` or `NULL` | Impute with product median `unit_price` if available; if no valid price exists for SKU, quarantine | Cleaned (`IMPUTED_PRICE`) or Quarantined |
| `raw_stock_on_hand` | `< 0` (negative stock) | Preserve `raw_stock_on_hand`; set `cleaned_stock_on_hand = 0` for analytical KPIs | Cleaned (`NEGATIVE_STOCK_CLAMPED`) |
| `raw_stock_on_hand` | `NULL` | Preserve `NULL` in `raw_stock_on_hand`; set `cleaned_stock_on_hand = 0` | Cleaned (`NULL_STOCK_IMPUTED_ZERO`) |
| `actual_lead_time_days` | `NULL` or `<= 0` | Impute with supplier's `contract_lead_time_days` | Cleaned (`IMPUTED_LEAD_TIME`) |
| Exact duplicate rows | Duplicate primary/business key | Retain first occurrence; route duplicate rows to `quarantined_records.csv` | Quarantined (`DUPLICATE_RECORD`) |
| Active SKU with `0` sales | `total_units_sold = 0` in window | Retain in `DIM_PRODUCT` and `FACT_INVENTORY` with `ADD = 0.0000` | Cleaned (`NO_DEMAND`) |

* **FR06 — Co-Occurring Anomaly Flagging:** Where multiple cleaning flags apply to a single inventory record (for example, clamped negative stock and zero sales), the system shall preserve individual boolean indicator columns (`is_negative_stock_clamped`, `is_missing_imputed`, `is_no_demand`) alongside a primary `anomaly_flag` ordered by severity (`NEGATIVE_STOCK_CLAMPED` > `NULL_STOCK_IMPUTED_ZERO` > `NO_DEMAND` > `NONE`).
* **FR07 — Automated Data-Quality Log & Report:** On every run, `clean_and_transform.py` shall write a timestamped, line-delimited log (`data/logs/cleaning.log`) and a structured summary (`docs/data_quality_report.md`) proving that `raw_row_count == cleaned_row_count + quarantined_row_count` for every dataset.
* **FR08 — Pre-Load & Oracle Schema Validation:** A validation script (`src/validate_cleaned_data.py`) shall verify schema headers, data types, non-negative constraints, and referential key completeness prior to Oracle loading. Oracle DDL (`sql/01_ddl_tables.sql`) shall enforce `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, and named `CHECK` constraints.

### 3.3 Inventory, Sales & Reorder-Point Analysis
* **FR09 — Sales Trend & Demand Analysis:** Python (`src/kpi_and_charts.py`) and Oracle SQL views shall aggregate daily, weekly, and monthly sales volume and revenue across `DIM_DATE`, product categories, and warehouses, and compute SKU–warehouse Average Daily Demand ($\text{ADD}$) and sample daily demand standard deviation ($\sigma_D$, using `ddof=1` in Python and `STDDEV_SAMP` in Oracle).
* **FR10 — Supplier Lead-Time & Variation Analysis:** Python and Oracle SQL views (`VW_SUPPLIER_LEAD_TIME`) shall compute mean actual lead time ($\text{LT}$), minimum/maximum lead time, and sample lead-time standard deviation ($\sigma_{\text{LT}}$) per supplier, product, and warehouse. For pairs with fewer than two purchase orders ($N < 2$), $\sigma_{\text{LT}}$ shall return `NULL` (or `0.0000` when explicitly coalesced for display, documented clearly) without throwing runtime errors.
* **FR11 — Safety Stock ($\text{SS}$) & Reorder Point ($\text{ROP}$) Calculation:** Both Python and Oracle SQL views (`VW_INVENTORY_KPI_SUMMARY`) shall compute:
  $$\text{SS} = 1.65 \times \sigma_D \times \sqrt{\text{LT}}$$
  $$\text{ROP} = (\text{ADD} \times \text{LT}) + \text{SS}$$
  retaining at least **4 decimal places** (`NUMBER(14,4)`) during storage and comparison.
* **FR12 — Stock Cover ($\text{SC}$) & Recommended Order Quantity:** Both Python and Oracle SQL views shall compute Stock Cover in days as $\text{cleaned\_stock\_on\_hand} / \text{ADD}$ when $\text{ADD} > 0$, returning `NULL` when $\text{ADD} = 0$, and compute `recommended_order_qty` according to `BR08`.
* **FR13 — Deterministic Alert Classification:** Every SKU–warehouse inventory record on the latest `snapshot_date` shall be classified using the exact ordered precedence defined in `BR07`:
  1. `ADD = 0` $\rightarrow$ `NO_DEMAND`
  2. `ADD > 0` and `Current_Stock = 0` $\rightarrow$ `CRITICAL_ZERO_STOCK`
  3. `ADD > 0` and `Current_Stock <= ROP` $\rightarrow$ `WARNING_BELOW_ROP`
  4. Otherwise $\rightarrow$ `HEALTHY`

### 3.4 Oracle Database & PL/SQL Operations
* **FR14 — Oracle Schema & Data Loading:** Numbered Oracle SQL scripts (`01_ddl_tables.sql`, `02_load_data.sql`, `03_analytical_queries.sql`, `04_views.sql`, `05_plsql_stock_alert_proc.sql`) shall create all tables, load 100% of cleaned CSV rows with zero rejected records (`.bad` file empty and CSV row count equal to Oracle table row count), and expose analytical queries and views.
* **FR15 — Idempotent PL/SQL Stock-Alert Procedure:** An Oracle PL/SQL stored procedure (`SP_GENERATE_STOCK_ALERTS`) shall evaluate the latest `snapshot_date` from `VW_INVENTORY_KPI_SUMMARY` and `MERGE` qualifying records (`CRITICAL_ZERO_STOCK` and `WARNING_BELOW_ROP` only; `NO_DEMAND` and `HEALTHY` excluded from operational stock-out alerts) into `INVENTORY_ALERTS`. The procedure shall log execution metadata and errors into `ALERT_EXECUTION_LOG`, execute `ROLLBACK` on unexpected exceptions, raise structured `RAISE_APPLICATION_ERROR` codes (`-20001` through `-20003`), and commit cleanly upon success.
* **FR16 — Oracle View CSV Export for BI:** A reproducible export script (`sql/06_export_views_to_csv.sql` or Python `oracledb` export utility) shall export `VW_INVENTORY_KPI_SUMMARY`, `VW_SUPPLIER_LEAD_TIME`, `INVENTORY_ALERTS`, `DIM_DATE`, `DIM_PRODUCT`, `DIM_WAREHOUSE`, `DIM_SUPPLIER`, and aggregated `FACT_SALES` to `data/oracle_exports/*.csv` for Power BI import.

### 3.5 Visualization, Power BI Reporting & Verification
* **FR17 — Exploratory Python Charts:** `src/kpi_and_charts.py` shall generate and save **4 high-resolution PNG charts** (`300 DPI`) using Matplotlib/Seaborn:
  1. `chart_01_monthly_sales_trend.png` (Time-series sales trend by category)
  2. `chart_02_stock_status_distribution.png` (SKU count by alert classification across warehouses)
  3. `chart_03_supplier_lead_time_variation.png` (Boxplot/error-bar comparison of supplier lead times)
  4. `chart_04_stock_cover_vs_rop.png` (Top at-risk SKUs comparing Current Stock vs. ROP)
* **FR18 — Interactive Power BI Desktop Dashboard (Import Mode):** A Power BI Desktop report (`powerbi/inventory_stockout_dashboard.pbix`) shall connect in **Import mode** to `data/oracle_exports/*.csv`, implement a star-schema relationship model, include the exact KPI cards, pages, DAX measures (`STDEV.S`), conditional formatting, and slicer sync rules defined in Section 7, and export to a complete multi-page PDF (`powerbi/detailed_dashboard_export.pdf`).
* **FR19 — Independent 10-SKU Manual Verification:** A verification workbook/document (`docs/rop_manual_verification_10_skus.md`) shall record independent step-by-step manual calculations (performed via calculator/spreadsheet formulas prior to comparing with code) for **10 purposefully selected SKUs** covering: (1) `CRITICAL_ZERO_STOCK`, (2) `NEGATIVE_STOCK_CLAMPED`, (3) `WARNING_BELOW_ROP`, (4) `HEALTHY`, (5) `NO_DEMAND` (`ADD = 0`), (6) SKU with $N = 1$ daily demand observation ($\sigma_D$ edge case), (7) SKU with $N = 1$ purchase order ($\sigma_{\text{LT}}$ edge case), (8) high-demand fast mover, (9) slow-moving high-lead-time SKU, and (10) imputed price/lead-time SKU.
* **FR20 — End-to-End Test Suite & Insights Summary:** All functional, edge-case, and database constraint tests shall be executed and recorded with actual run timestamps and Git commit hashes in `docs/test_cases_and_results.md`, accompanied by a business findings report (`docs/insights_summary.md`).

---

## 4. Non-Functional Requirements

| ID | Quality Attribute | Measurable Specification |
| :--- | :--- | :--- |
| **NFR01** | **Cross-Platform Calculation Parity** | All intermediate calculations for $\text{ADD}$, $\sigma_D$, $\text{SS}$, $\text{ROP}$, and Stock Cover shall execute at full floating-point precision (`float64` in Python, `NUMBER(14,4)` in Oracle, `Double` in Power BI) and round to 2 decimal places **only at display**. Across all SKUs, Python and Oracle SQL view outputs shall agree within $\pm 0.0001$ units/days, and Power BI DAX measures shall agree within $\pm 0.01$ display units. |
| **NFR02** | **Deterministic Reproducibility** | Dependencies shall be pinned in `requirements.txt`. Synthetic generation and cleaning scripts shall fix `seed = 42`, enforce `lineterminator='\n'`, and format floats deterministically (`%.4f` for rate/threshold columns) so consecutive runs produce identical SHA-256 file hashes. |
| **NFR03** | **Database Integrity & Constraint Enforcement** | Oracle DDL shall enforce primary keys, foreign keys, `NOT NULL` rules, and named `CHECK` constraints (`CHK_SALES_QTY_POS`, `CHK_INV_STOCK_NONNEG`, `CHK_PO_DATES_VALID`, `CHK_PO_QTY_POS`, `CHK_ALERT_CLASS`). Direct-path loads that bypass constraints shall not be used. |
| **NFR04** | **Complete Schema & Dictionary Traceability** | 100% of columns across all cleaned CSVs, Oracle tables, and Oracle views shall be documented in `docs/data_dictionary.md`, verified automatically by `src/validate_cleaned_data.py` with zero undocumented columns. |
| **NFR05** | **Code Quality & Maintainability** | Every Python and SQL file shall contain a standardized header docstring/comment block stating purpose, inputs, outputs, and formulas; Python scripts shall pass `flake8` (max line length 100) without syntax/unused-import errors, and SQL scripts shall use consistent `UPPER_SNAKE_CASE` keywords and table/column identifiers. |
| **NFR06** | **Execution Performance Baseline** | On the target dataset scale (expected `50,000`–`150,000` sales rows and `2,500`–`10,000` SKU–warehouse inventory rows on a standard student Windows laptop with $\ge 8\text{ GB}$ RAM), Python batch scripts, Oracle view queries (`SET TIMING ON`, mean of 3 runs), and `SP_GENERATE_STOCK_ALERTS` shall each complete in under `15 seconds`. Actual measured timings shall be logged only after execution. |
| **NFR07** | **Security & Credential Hygiene** | Oracle usernames, passwords, and connection strings shall be loaded from local environment variables or a gitignored `.env` file (with `.env.example` committed); zero credentials or raw licenced Kaggle CSVs shall appear in Git commit history. |
| **NFR08** | **Error Handling & Exit Codes** | Python scripts shall exit with code `0` on success and non-zero exit codes (`1` for file/schema error, `2` for validation failure) with structured log entries (`YYYY-MM-DD HH:MM:SS | LEVEL | MODULE | MESSAGE`). PL/SQL procedures shall log errors to `ALERT_EXECUTION_LOG` and roll back partial transactions. |
| **NFR09** | **Portability & Setup Documentation** | `README.md` shall provide step-by-step setup instructions covering Python virtual environment setup, Kaggle dataset placement and checksum check, Oracle script execution order (`01` through `06`), and Power BI CSV refresh steps. |

---

## 5. Business Rules and KPI Definitions

All three layers (Python, Oracle SQL/PL/SQL, and Power BI) shall implement the following exact mathematical rules and precedence logic:

### 5.1 Observation Window and Demand Rules
* **BR01 — Analysis Observation Window ($T_{\text{days}}$):** Defined as the inclusive calendar day span across the cleaned sales dataset (using `TRUNC(order_date)` in Oracle to strip time components):
  $$T_{\text{days}} = (\text{Max\_Sale\_Date} - \text{Min\_Sale\_Date}) + 1$$
  *(Measured in `calendar days`.)*
* **BR02 — Average Daily Demand ($\text{ADD}$):** Computed per `(product_id, warehouse_id)` pair over $T_{\text{days}}$ (`units/day`, stored to 4 decimal places):
  $$\text{ADD} = \frac{\sum \text{Units\_Sold}_{p,w}}{T_{\text{days}}}$$
  *If a product–warehouse pair has zero sales during $T_{\text{days}}$, $\sum \text{Units\_Sold}_{p,w} = 0$, so $\text{ADD} = 0.0000\text{ units/day}$.*
* **BR03 — Sample Standard Deviation of Daily Demand ($\sigma_D$):** Computed per `(product_id, warehouse_id)` across all $T_{\text{days}}$ calendar days in the observation window (explicitly filling days with zero sales as `0` units so every day in $T_{\text{days}}$ is represented):
  $$\sigma_D = \sqrt{\frac{1}{T_{\text{days}} - 1} \sum_{t=1}^{T_{\text{days}}} (D_t - \text{ADD})^2}$$
  * **Platform Functions:** Python `pd.Series.std(ddof=1)`, Oracle `STDDEV_SAMP(daily_units)`, Power BI `STDEV.S(...)`.
  * **Edge Case ($T_{\text{days}} < 2$ or single observation):** If fewer than 2 daily observations exist for a series, $\sigma_D$ is mathematically undefined; the system shall set $\sigma_D = 0.0000$ via `COALESCE(..., 0)` so $\text{SS} = 0.0000$ rather than failing with `NULL` propagation or division-by-zero.

### 5.2 Lead Time, Safety Stock & Reorder Point Rules
* **BR04 — Supplier Lead Time ($\text{LT}$) & Descriptive Lead-Time Variation ($\sigma_{\text{LT}}$):**
  * Mean actual lead time (`calendar days`) per `(product_id, supplier_id, warehouse_id)` from `FACT_PURCHASE_ORDERS`:
    $$\text{LT} = \frac{1}{N} \sum_{i=1}^{N} (\text{TRUNC}(\text{receipt\_date}_i) - \text{TRUNC}(\text{order\_date}_i))$$
    *(If no historical PO exists for a pair, fallback to `DIM_SUPPLIER.contract_lead_time_days`.)*
  * Sample lead-time standard deviation $\sigma_{\text{LT}}$ (`STDDEV_SAMP` / `ddof=1`) is computed for supplier performance reporting. When $N < 2$, $\sigma_{\text{LT}}$ is stored as `NULL` (displayed as `"N/A (Single Order)"` in reports).
* **BR05 — Safety Stock ($\text{SS}$) — FINALIZED FORMULA:**
  $$\text{SS} = Z \times \sigma_D \times \sqrt{\text{LT}}$$
  where:
  * $Z = 1.65$ (fixed constant representing a 95% one-tailed service level; hardcoded as `1.65` across Python, Oracle SQL, and Power BI DAX).
  * $\sigma_D =$ sample standard deviation of daily demand (`units/day`, `ddof=1` / `STDDEV_SAMP` / `STDEV.S`).
  * $\text{LT} =$ mean supplier lead time (`days`).
  * **Explicit Modeling Assumption:** This formula assumes a **fixed (constant) supplier lead time** $\text{LT}$ during safety stock sizing.
  * **Precision:** Computed at full precision and stored to at least **4 decimal places** (`NUMBER(14,4)`).
* **BR06 — Reorder Point ($\text{ROP}$):**
  $$\text{ROP} = (\text{ADD} \times \text{LT}) + \text{SS}$$
  *(Measured in `units`, stored to at least **4 decimal places** (`NUMBER(14,4)`), rounded to 2 decimal places only for display.)*

### 5.3 Stock Cover, Alert Precedence & Replenishment Rules
* **BR07 — Stock Cover ($\text{SC}$):** Measured in `calendar days` (stored to 4 decimal places, displayed to 1–2 decimal places):
  $$\text{SC} = \begin{cases} \dfrac{\text{Current\_Stock}}{\text{ADD}}, & \text{if } \text{ADD} > 0 \\ \text{NULL}, & \text{if } \text{ADD} = 0 \end{cases}$$
  *(Where `Current_Stock` equals `cleaned_stock_on_hand` after negative-stock clamping.)*
* **BR08 — Alert Classification & Severity Precedence — FINALIZED LOGIC:**
  Evaluated strictly in the following top-down order on the latest `snapshot_date`:
  1. **Rule 1 (`ADD = 0`):** $\rightarrow$ `alert_classification = 'NO_DEMAND'`
     * *Operational Meaning:* Informational status only (stagnant/zero-demand SKU). **Shall NOT** generate a critical stock-out alert in `INVENTORY_ALERTS` even if `Current_Stock = 0`.
  2. **Rule 2 (`ADD > 0` AND `Current_Stock = 0`):** $\rightarrow$ `alert_classification = 'CRITICAL_ZERO_STOCK'`
     * *Operational Meaning:* Active product completely out of stock; immediate lost-sales risk. Written to `INVENTORY_ALERTS`.
  3. **Rule 3 (`ADD > 0` AND `Current_Stock <= ROP`):** $\rightarrow$ `alert_classification = 'WARNING_BELOW_ROP'`
     * *Operational Meaning:* Active product has breached its reorder threshold; replenishment required before stock-out occurs. Written to `INVENTORY_ALERTS`.
  4. **Rule 4 (Otherwise, i.e., `ADD > 0` AND `Current_Stock > ROP`):** $\rightarrow$ `alert_classification = 'HEALTHY'`
     * *Operational Meaning:* Sufficient stock on hand above reorder point. **Shall NOT** be written to `INVENTORY_ALERTS`.
* **BR09 — Recommended Order Quantity (`recommended_order_qty`):**
  For records classified as `CRITICAL_ZERO_STOCK` or `WARNING_BELOW_ROP`, the target order-up-to level covers lead-time demand, safety stock, and a standard `7-day` review cycle, netted against available inventory position (`Current_Stock + on_order_qty`):
  $$\text{Recommended\_Order\_Qty} = \max\Big(0,\; \lceil \text{ROP} + (\text{ADD} \times 7) - (\text{Current\_Stock} + \text{on\_order\_qty}) \rceil\Big)$$
  *(Rounded up to whole integer units via `CEIL`; equals `0` for `HEALTHY` and `NO_DEMAND` items.)*

---

## 6. System Architecture

```text
+---------------------------------------------------------------------------------------+
| TIER 1: PYTHON INGESTION, SYNTHETIC GENERATION & CLEANING LAYER                       |
|  [data/raw/Retail_Transaction_Dataset.csv] (Read-only, SHA-256 verified, .gitignored) |
|         +                                                                             |
|  [src/generate_synthetic_data.py (seed=42)]                                           |
|         |                                                                             |
|         v                                                                             |
|  [src/clean_and_transform.py] ---> Invalid rows ---> [data/quarantine/*.csv]          |
|         |                     ---> Audit trail  ---> [data/logs/cleaning.log]         |
|         v                                                                             |
|  [data/cleaned/*.csv] (Deterministic \n line endings, %.4f float formatting)          |
|         |                                                                             |
|         +---> [src/kpi_and_charts.py] ---> [output/charts/*.png] + Cross-Check CSV    |
+---------------------------------------------------------------------------------------+
                                           |
                                           v
+---------------------------------------------------------------------------------------+
| TIER 2: ORACLE DATABASE & PL/SQL AUTOMATION LAYER (Oracle XE 21c / 23ai Free)         |
|  [sql/01_ddl_tables.sql]  ---> Dimensional Star Schema + PK/FK/Named CHECKs           |
|  [sql/02_load_data.sql]   ---> Loads data/cleaned/*.csv (0 .bad rows)                 |
|  [sql/03_analytical_queries.sql] ---> Sales trends, zero-stock, lead-time variation   |
|  [sql/04_views.sql]       ---> VW_INVENTORY_KPI_SUMMARY, VW_SUPPLIER_LEAD_TIME        |
|  [sql/05_plsql_stock_alert_proc.sql] ---> SP_GENERATE_STOCK_ALERTS (MERGE into        |
|                                           INVENTORY_ALERTS + ALERT_EXECUTION_LOG)     |
|  [sql/06_export_views_to_csv.sql]    ---> Exports curated CSVs to data/oracle_exports/ |
+---------------------------------------------------------------------------------------+
                                           |
                                           v
+---------------------------------------------------------------------------------------+
| TIER 3: POWER BI DESKTOP PRESENTATION & VERIFICATION LAYER (Windows / Import Mode)    |
|  [data/oracle_exports/*.csv] ---> Static Snapshot Import into Power BI Desktop (.pbix)|
|         |                                                                             |
|         +---> 4-Page Interactive Dashboard (Executive KPIs, Alerts, Trends, Suppliers)|
|         +---> Detailed PDF Export [powerbi/detailed_dashboard_export.pdf]             |
|         +---> 10-SKU Manual Audit & Executed Test Cases [docs/*.md]                   |
+---------------------------------------------------------------------------------------+
```

### Architectural Notes
1. **Deliberate Dual KPI Computation for Cross-Validation:** Python computes $\text{ADD}$, $\sigma_D$, $\text{SS}$, $\text{ROP}$, Stock Cover, and alert classes on `data/cleaned/*.csv` independently of Oracle SQL views so that automated comparison tests can verify 100% mathematical parity across both engines before exporting to Power BI.
2. **Snapshot / Import BI Architecture:** Power BI Desktop imports static CSV snapshots exported from Oracle views (`data/oracle_exports/`). This eliminates the need for a Windows On-Premises Data Gateway or live database exposure while guaranteeing that `INVENTORY_ALERTS` generated by Oracle PL/SQL are displayed directly in the dashboard.

---

## 7. Database Entities and Schema Requirements (Oracle SQL / PL/SQL)

All tables follow a **dimensional (star) model** in Oracle Database using consistent `UPPER_SNAKE_CASE` table and column names (mapped 1:1 from `lower_snake_case` CSV headers).

### 7.1 Table Definitions & Keys

1. **`DIM_DATE`** *(Calendar Dimension for Time-Series & Power BI Date Intelligence)*
   * `DATE_KEY` (`NUMBER(8)` — `PRIMARY KEY`, format `YYYYMMDD`)
   * `FULL_DATE` (`DATE` — `NOT NULL`, `UNIQUE`)
   * `CALENDAR_YEAR` (`NUMBER(4)` — `NOT NULL`)
   * `CALENDAR_QUARTER` (`NUMBER(1)` — `NOT NULL`, `CHECK (CALENDAR_QUARTER BETWEEN 1 AND 4)`)
   * `MONTH_NUM` (`NUMBER(2)` — `NOT NULL`, `CHECK (MONTH_NUM BETWEEN 1 AND 12)`)
   * `MONTH_NAME` (`VARCHAR2(15)` — `NOT NULL`)
   * `WEEK_OF_YEAR` (`NUMBER(2)` — `NOT NULL`)
   * `DAY_OF_WEEK` (`VARCHAR2(12)` — `NOT NULL`)
   * `IS_WEEKEND` (`CHAR(1)` — `NOT NULL`, `CHECK (IS_WEEKEND IN ('Y', 'N'))`)

2. **`DIM_PRODUCT`** *(Product Master Dimension)*
   * `PRODUCT_ID` (`VARCHAR2(30)` — `PRIMARY KEY`)
   * `PRODUCT_NAME` (`VARCHAR2(150)` — `NOT NULL`)
   * `CATEGORY` (`VARCHAR2(80)` — `NOT NULL`)
   * `SUB_CATEGORY` (`VARCHAR2(80)`)
   * `UNIT_PRICE` (`NUMBER(12,2)` — `NOT NULL`, `CONSTRAINT CHK_PROD_PRICE_POS CHECK (UNIT_PRICE > 0)`)
   * `DATA_SOURCE` (`VARCHAR2(20)` — `NOT NULL`, `CONSTRAINT CHK_PROD_SRC CHECK (DATA_SOURCE IN ('KAGGLE', 'SYNTHETIC'))`)
   * `IS_SYNTHETIC` (`NUMBER(1)` — `NOT NULL`, `CONSTRAINT CHK_PROD_SYN CHECK (IS_SYNTHETIC IN (0, 1))`)

3. **`DIM_WAREHOUSE`** *(Warehouse Location Dimension)*
   * `WAREHOUSE_ID` (`VARCHAR2(30)` — `PRIMARY KEY`)
   * `WAREHOUSE_NAME` (`VARCHAR2(100)` — `NOT NULL`)
   * `CITY` (`VARCHAR2(80)` — `NOT NULL`)
   * `REGION` (`VARCHAR2(50)` — `NOT NULL`)
   * `CAPACITY_UNITS` (`NUMBER(12,0)` — `NOT NULL`, `CONSTRAINT CHK_WH_CAP_POS CHECK (CAPACITY_UNITS > 0)`)
   * `DATA_SOURCE` (`VARCHAR2(20)` — `NOT NULL`)
   * `IS_SYNTHETIC` (`NUMBER(1)` — `NOT NULL`, `CONSTRAINT CHK_WH_SYN CHECK (IS_SYNTHETIC IN (0, 1))`)

4. **`DIM_SUPPLIER`** *(Supplier Master Dimension)*
   * `SUPPLIER_ID` (`VARCHAR2(30)` — `PRIMARY KEY`)
   * `SUPPLIER_NAME` (`VARCHAR2(120)` — `NOT NULL`)
   * `CONTRACT_LEAD_TIME_DAYS` (`NUMBER(6,2)` — `NOT NULL`, `CONSTRAINT CHK_SUP_LT_POS CHECK (CONTRACT_LEAD_TIME_DAYS > 0)`)
   * `RELIABILITY_TIER` (`VARCHAR2(20)` — `NOT NULL`, `CONSTRAINT CHK_SUP_TIER CHECK (RELIABILITY_TIER IN ('HIGH', 'MEDIUM', 'LOW'))`)
   * `DATA_SOURCE` (`VARCHAR2(20)` — `NOT NULL`)
   * `IS_SYNTHETIC` (`NUMBER(1)` — `NOT NULL`, `CONSTRAINT CHK_SUP_SYN CHECK (IS_SYNTHETIC IN (0, 1))`)

5. **`BRIDGE_PRODUCT_SUPPLIER`** *(Product-to-Supplier Mapping Table)*
   * `PRODUCT_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)`)
   * `SUPPLIER_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_SUPPLIER(SUPPLIER_ID)`)
   * `IS_PRIMARY_SUPPLIER` (`NUMBER(1)` — `NOT NULL`, `CHECK (IS_PRIMARY_SUPPLIER IN (0, 1))`)
   * `IS_SYNTHETIC` (`NUMBER(1)` — `NOT NULL`, `CHECK (IS_SYNTHETIC IN (0, 1))`)
   * `PRIMARY KEY (PRODUCT_ID, SUPPLIER_ID)`

6. **`FACT_SALES`** *(Cleaned Sales Transactions Fact)*
   * `SALE_ID` (`VARCHAR2(40)` — `PRIMARY KEY`)
   * `DATE_KEY` (`NUMBER(8)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_DATE(DATE_KEY)`)
   * `ORDER_DATE` (`DATE` — `NOT NULL`)
   * `PRODUCT_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)`)
   * `WAREHOUSE_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_WAREHOUSE(WAREHOUSE_ID)`)
   * `QUANTITY_SOLD` (`NUMBER(10,0)` — `NOT NULL`, `CONSTRAINT CHK_SALES_QTY_POS CHECK (QUANTITY_SOLD > 0)`)
   * `SALES_AMOUNT` (`NUMBER(14,2)` — `NOT NULL`, `CONSTRAINT CHK_SALES_AMT_NONNEG CHECK (SALES_AMOUNT >= 0)`)
   * `DATA_SOURCE` (`VARCHAR2(20)` — `NOT NULL`)
   * `IS_SYNTHETIC` (`NUMBER(1)` — `NOT NULL`, `CONSTRAINT CHK_SALES_SYN CHECK (IS_SYNTHETIC IN (0, 1))`) *(Note: `WAREHOUSE_ID_IS_SYNTHETIC` tracked in metadata/cleaning log when mapped onto Kaggle rows.)*

7. **`FACT_INVENTORY`** *(Inventory Snapshot Fact)*
   * `INVENTORY_ID` (`VARCHAR2(40)` — `PRIMARY KEY`)
   * `DATE_KEY` (`NUMBER(8)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_DATE(DATE_KEY)`)
   * `SNAPSHOT_DATE` (`DATE` — `NOT NULL`)
   * `PRODUCT_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)`)
   * `WAREHOUSE_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_WAREHOUSE(WAREHOUSE_ID)`)
   * `SUPPLIER_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_SUPPLIER(SUPPLIER_ID)`)
   * `RAW_STOCK_ON_HAND` (`NUMBER(12,0)`) *(Allows negative raw values for audit)*
   * `CLEANED_STOCK_ON_HAND` (`NUMBER(12,0)` — `NOT NULL`, `CONSTRAINT CHK_INV_STOCK_NONNEG CHECK (CLEANED_STOCK_ON_HAND >= 0)`)
   * `ON_ORDER_QTY` (`NUMBER(12,0)` — `NOT NULL`, `CONSTRAINT CHK_INV_ONORDER_NONNEG CHECK (ON_ORDER_QTY >= 0)`)
   * `ANOMALY_FLAG` (`VARCHAR2(30)` — `NOT NULL`)
   * `DATA_SOURCE` (`VARCHAR2(20)` — `NOT NULL`)
   * `IS_SYNTHETIC` (`NUMBER(1)` — `NOT NULL`, `CONSTRAINT CHK_INV_SYN CHECK (IS_SYNTHETIC IN (0, 1))`)
   * `CONSTRAINT UQ_INV_PROD_WH_SNAP UNIQUE (PRODUCT_ID, WAREHOUSE_ID, SNAPSHOT_DATE)`

8. **`FACT_PURCHASE_ORDERS`** *(Historical Replenishment & Lead-Time Fact)*
   * `PO_ID` (`VARCHAR2(40)` — `PRIMARY KEY`)
   * `PRODUCT_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)`)
   * `SUPPLIER_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_SUPPLIER(SUPPLIER_ID)`)
   * `WAREHOUSE_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_WAREHOUSE(WAREHOUSE_ID)`)
   * `ORDER_DATE` (`DATE` — `NOT NULL`)
   * `RECEIPT_DATE` (`DATE` — `NOT NULL`)
   * `ORDERED_QTY` (`NUMBER(12,0)` — `NOT NULL`, `CONSTRAINT CHK_PO_QTY_POS CHECK (ORDERED_QTY > 0)`)
   * `ACTUAL_LEAD_TIME_DAYS` (`NUMBER(8,2)` — `NOT NULL`, `CONSTRAINT CHK_PO_LT_NONNEG CHECK (ACTUAL_LEAD_TIME_DAYS >= 0)`)
   * `DATA_SOURCE` (`VARCHAR2(20)` — `NOT NULL`)
   * `IS_SYNTHETIC` (`NUMBER(1)` — `NOT NULL`, `CONSTRAINT CHK_PO_SYN CHECK (IS_SYNTHETIC IN (0, 1))`)
   * `CONSTRAINT CHK_PO_DATES_VALID CHECK (RECEIPT_DATE >= ORDER_DATE)`

9. **`INVENTORY_ALERTS`** *(PL/SQL Generated Stock-Out & Replenishment Alerts)*
   * `ALERT_ID` (`NUMBER GENERATED BY DEFAULT AS IDENTITY` — `PRIMARY KEY`)
   * `SNAPSHOT_DATE` (`DATE` — `NOT NULL`)
   * `PRODUCT_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_PRODUCT(PRODUCT_ID)`)
   * `WAREHOUSE_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_WAREHOUSE(WAREHOUSE_ID)`)
   * `SUPPLIER_ID` (`VARCHAR2(30)` — `NOT NULL`, `FOREIGN KEY` $\rightarrow$ `DIM_SUPPLIER(SUPPLIER_ID)`)
   * `CURRENT_STOCK` (`NUMBER(12,0)` — `NOT NULL`)
   * `ADD_VALUE` (`NUMBER(14,4)` — `NOT NULL`)
   * `SAFETY_STOCK` (`NUMBER(14,4)` — `NOT NULL`)
   * `REORDER_POINT` (`NUMBER(14,4)` — `NOT NULL`)
   * `STOCK_COVER_DAYS` (`NUMBER(14,4)`)
   * `ALERT_CLASSIFICATION` (`VARCHAR2(30)` — `NOT NULL`, `CONSTRAINT CHK_ALERT_CLASS CHECK (ALERT_CLASSIFICATION IN ('CRITICAL_ZERO_STOCK', 'WARNING_BELOW_ROP'))`)
   * `RECOMMENDED_ORDER_QTY` (`NUMBER(12,0)` — `NOT NULL`)
   * `ALERT_STATUS` (`VARCHAR2(20)` — `DEFAULT 'OPEN' NOT NULL`, `CONSTRAINT CHK_ALERT_STAT CHECK (ALERT_STATUS IN ('OPEN', 'ACKNOWLEDGED', 'RESOLVED'))`)
   * `GENERATED_AT` (`TIMESTAMP` — `DEFAULT SYSTIMESTAMP NOT NULL`)
   * `CONSTRAINT UQ_ALERT_PROD_WH_SNAP UNIQUE (PRODUCT_ID, WAREHOUSE_ID, SNAPSHOT_DATE)` *(Idempotency key for `MERGE`)*

10. **`ALERT_EXECUTION_LOG`** *(PL/SQL Batch Run & Exception Log)*
    * `LOG_ID` (`NUMBER GENERATED BY DEFAULT AS IDENTITY` — `PRIMARY KEY`)
    * `RUN_TIMESTAMP` (`TIMESTAMP` — `DEFAULT SYSTIMESTAMP NOT NULL`)
    * `TARGET_SNAPSHOT_DATE` (`DATE`)
    * `ROWS_PROCESSED` (`NUMBER(10,0)`)
    * `ALERTS_UPSERTED` (`NUMBER(10,0)`)
    * `EXECUTION_STATUS` (`VARCHAR2(20)` — `NOT NULL`, `CHECK (EXECUTION_STATUS IN ('SUCCESS', 'FAILED'))`)
    * `ERROR_CODE` (`VARCHAR2(20)`)
    * `ERROR_MESSAGE` (`VARCHAR2(4000)`)

### 7.2 Required Oracle Views (`sql/04_views.sql`)
* **`VW_DAILY_DEMAND_STATS`:** Computes `ADD` (`NUMBER(14,4)`) and `SIGMA_D` (`STDDEV_SAMP` across all $T_{\text{days}}$ dates, zero-filled for non-sale days, stored as `NUMBER(14,4)`) per `(PRODUCT_ID, WAREHOUSE_ID)`.
* **`VW_SUPPLIER_LEAD_TIME`:** Computes `PO_COUNT`, `AVG_LEAD_TIME_DAYS` (`NUMBER(14,4)`), `MIN_LEAD_TIME_DAYS`, `MAX_LEAD_TIME_DAYS`, and `STDDEV_LEAD_TIME_DAYS` (`STDDEV_SAMP`, `NULL` when `PO_COUNT < 2`) per `(PRODUCT_ID, SUPPLIER_ID, WAREHOUSE_ID)`.
* **`VW_INVENTORY_KPI_SUMMARY`:** Joins `FACT_INVENTORY` (for `MAX(SNAPSHOT_DATE)`), `DIM_PRODUCT`, `DIM_WAREHOUSE`, `DIM_SUPPLIER`, `VW_DAILY_DEMAND_STATS`, and `VW_SUPPLIER_LEAD_TIME` to compute `SAFETY_STOCK` ($1.65 \times \sigma_D \times \sqrt{\text{LT}}$), `REORDER_POINT`, `STOCK_COVER_DAYS`, `ALERT_CLASSIFICATION` (using exact `BR08` order), and `RECOMMENDED_ORDER_QTY` (`BR09`).

---

## 8. Power BI Requirements (Snapshot / Import Workflow)

### 8.1 Data Connection & Refresh Architecture
* **Connection Mode:** Power BI Desktop (Windows) shall use **Import mode** connected to local CSV files exported from Oracle views (`data/oracle_exports/*.csv`).
* **Workflow Clarification:** Because this is a static snapshot/import workflow, refreshing the dashboard requires re-running the Oracle export script and clicking **Refresh** in Power BI Desktop. No live Oracle ODBC/DirectQuery connection or Power BI Service web link is claimed unless explicitly configured and verified during final submission.

### 8.2 Star-Schema Model in Power BI
* Fact tables imported: `VW_INVENTORY_KPI_SUMMARY`, `INVENTORY_ALERTS`, `VW_SUPPLIER_LEAD_TIME`, and monthly/daily aggregated `FACT_SALES`.
* Dimension tables imported: `DIM_DATE` (marked as Date Table on `FULL_DATE`), `DIM_PRODUCT`, `DIM_WAREHOUSE`, and `DIM_SUPPLIER`, linked via single-direction (`1:*`) relationships on `DATE_KEY`, `PRODUCT_ID`, `WAREHOUSE_ID`, and `SUPPLIER_ID`.

### 8.3 Standardized DAX Measures (Mapped to Business Rules)
* `Total Active SKUs` = `DISTINCTCOUNT(VW_INVENTORY_KPI_SUMMARY[PRODUCT_ID])`
* `Critical Zero-Stock SKUs` = `CALCULATE(COUNTROWS(VW_INVENTORY_KPI_SUMMARY), VW_INVENTORY_KPI_SUMMARY[ALERT_CLASSIFICATION] = "CRITICAL_ZERO_STOCK")`
* `Warning Below-ROP SKUs` = `CALCULATE(COUNTROWS(VW_INVENTORY_KPI_SUMMARY), VW_INVENTORY_KPI_SUMMARY[ALERT_CLASSIFICATION] = "WARNING_BELOW_ROP")`
* `No-Demand SKUs` = `CALCULATE(COUNTROWS(VW_INVENTORY_KPI_SUMMARY), VW_INVENTORY_KPI_SUMMARY[ALERT_CLASSIFICATION] = "NO_DEMAND")`
* `Average Stock Cover (Days)` = `AVERAGE(VW_INVENTORY_KPI_SUMMARY[STOCK_COVER_DAYS])` *(automatically ignores `BLANK`/`NULL` for `NO_DEMAND`)*
* `Average Supplier Lead Time (Days)` = `AVERAGE(VW_SUPPLIER_LEAD_TIME[AVG_LEAD_TIME_DAYS])`
* `Sample Daily Demand StdDev` = `STDEV.S(DailyDemandTable[DAILY_UNITS])` *(used where dynamic demand dispersion is displayed)*

### 8.4 Dashboard Pages, Visuals, Formatting & Slicers
* **Global Synced Slicers (Synced across Pages 1–3):** `DIM_WAREHOUSE[REGION]`, `DIM_WAREHOUSE[WAREHOUSE_NAME]`, `DIM_PRODUCT[CATEGORY]`, `DIM_SUPPLIER[SUPPLIER_NAME]`, and `VW_INVENTORY_KPI_SUMMARY[ALERT_CLASSIFICATION]`.
* **Page 1 — Executive Inventory & Stock-Out Overview:** 5 KPI cards (`Total Active SKUs`, `Critical Zero-Stock SKUs`, `Warning Below-ROP SKUs`, `No-Demand SKUs`, `Average Stock Cover (Days)`), stacked bar chart of stock status by warehouse, and donut chart of stock status breakdown.
* **Page 2 — PL/SQL Actionable Replenishment & Alerts:** Table visual bound to `INVENTORY_ALERTS` sorted by `ALERT_CLASSIFICATION` (`CRITICAL_ZERO_STOCK` first, then `WARNING_BELOW_ROP`) and ascending `STOCK_COVER_DAYS`; conditional formatting (`#D32F2F` red fill for `CRITICAL_ZERO_STOCK`, `#F57C00` amber fill for `WARNING_BELOW_ROP`, `#757575` grey badge for `NO_DEMAND` in summary tables).
* **Page 3 — Sales Trends & Demand Velocity:** Line chart of monthly/weekly sales units and revenue over `DIM_DATE[FULL_DATE]`, plus top-10 fast-moving vs. zero-demand SKU comparison table.
* **Page 4 — Supplier Lead-Time & Reliability Analysis:** Clustered bar/range chart comparing `AVG_LEAD_TIME_DAYS`, `MIN_LEAD_TIME_DAYS`, `MAX_LEAD_TIME_DAYS`, and `STDDEV_LEAD_TIME_DAYS` across suppliers and warehouses.
* **PDF Export Standard:** Exporting via *File $\rightarrow$ Export $\rightarrow$ Export to PDF* shall produce `powerbi/detailed_dashboard_export.pdf` containing all 4 pages with no cut-off visuals, error icons, or scroll-clipped alert headers.

---

## 9. Acceptance Criteria

Every requirement shall be verified against the following measurable acceptance criteria prior to project sign-off:

| AC ID | Covered Req. IDs | Measurable & Testable Acceptance Criterion |
| :--- | :--- | :--- |
| **AC01** | `FR01`, `FR03`, `FR04`, `NFR02`, `NFR07` | Original Kaggle CSV remains untouched in `data/raw/` (verified via SHA-256 hash) and is excluded by `.gitignore`; running `generate_synthetic_data.py` twice with `seed=42` yields identical SHA-256 hashes; `100%` of synthetic rows have `is_synthetic = 1` and `0` unmodified Kaggle rows have `is_synthetic = 1`. |
| **AC02** | `FR05`, `FR06`, `FR07`, `NFR08` | `clean_and_transform.py` exits with code `0`; `0` rows are silently dropped (`raw_rows == cleaned_rows + quarantined_rows`); `data/quarantine/quarantined_records.csv` contains all rejected rows with explicit reason codes; `data/logs/cleaning.log` records exact counts of imputed nulls, clamped negative stocks, duplicates, and `NO_DEMAND` SKUs. |
| **AC03** | `FR08`, `FR14`, `NFR03` | `sql/01_ddl_tables.sql` creates all 10 tables and named constraints with `0` Oracle errors; `sql/02_load_data.sql` loads `100%` of cleaned rows (`CSV row count == Oracle table row count`, `.bad` file empty); intentional test inserts violating PK (`ORA-00001`), FK (`ORA-02291`), and `CHECK` (`ORA-02290`) constraints are rejected by Oracle. |
| **AC04** | `FR09`, `FR10`, `FR11`, `FR12`, `NFR01` | Automated validation comparing Python KPI output against `VW_INVENTORY_KPI_SUMMARY` across `100%` of SKU–warehouse rows shows a maximum absolute difference $\le 0.0001$ for `ADD`, `SIGMA_D`, `SAFETY_STOCK`, `REORDER_POINT`, and `STOCK_COVER_DAYS`. |
| **AC05** | `FR19`, `NFR01` | `docs/rop_manual_verification_10_skus.md` documents independent hand/spreadsheet calculations for **10 distinct SKUs** (covering zero stock, clamped negative stock, below-ROP, healthy, `ADD=0`, $N=1$ demand day, and $N=1$ PO), matching Python, Oracle SQL view, and Power BI values within $\pm 0.01$. |
| **AC06** | `FR10`, `FR11`, `FR12`, `NFR08` | Edge-case test queries confirm `0` division-by-zero (`ORA-01476` / `ZeroDivisionError`) and `0` `NaN`/`NULL` crashes when `ADD = 0`, `raw_stock_on_hand < 0`, `stock_on_hand = 0`, missing non-key fields, or `N < 2` observations for sample standard deviation. |
| **AC07** | `FR13`, `FR15` | Executing `SP_GENERATE_STOCK_ALERTS` twice on the same `snapshot_date` completes idempotently (no duplicate alerts); a bidirectional Oracle `MINUS` query between `SELECT PRODUCT_ID, WAREHOUSE_ID, ALERT_CLASSIFICATION FROM VW_INVENTORY_KPI_SUMMARY WHERE ALERT_CLASSIFICATION IN ('CRITICAL_ZERO_STOCK', 'WARNING_BELOW_ROP')` and `SELECT PRODUCT_ID, WAREHOUSE_ID, ALERT_CLASSIFICATION FROM INVENTORY_ALERTS` returns `0` rows in both directions (`0` `NO_DEMAND` or `HEALTHY` rows present). |
| **AC08** | `FR16`, `FR18` | All required Oracle view CSVs export cleanly to `data/oracle_exports/`; `powerbi/inventory_stockout_dashboard.pbix` refreshes in Import mode with `0` errors, displays all 4 pages, KPI cards, conditional formatting, and synced slicers, and exports cleanly to `powerbi/detailed_dashboard_export.pdf` (4 pages, no clipped visuals). |
| **AC09** | `FR17`, `NFR05` | All 4 Matplotlib/Seaborn PNG charts generate at `300 DPI` in `output/charts/`; all Python scripts pass `flake8` and include standardized header blocks. |
| **AC10** | `NFR04`, `NFR06` | Automated dictionary check confirms `100%` of database and cleaned CSV columns are documented in `docs/data_dictionary.md`; execution timings for Python scripts, Oracle views (mean of 3 runs via `SET TIMING ON`), and Power BI refresh are measured and recorded in `docs/test_cases_and_results.md`. |
| **AC11** | `FR20`, `NFR09` | `docs/test_cases_and_results.md` contains actual executed test outputs stamped with execution timestamp and Git commit hash (no fabricated numbers), and `README.md` enables full reproduction from setup instructions. |
| **AC12** | All | All **20 deliverables** listed in the Section 11 Final Deliverables Checklist are complete, verified, and committed to the GitHub repository. |

---

## 10. Requirements Traceability Matrix

| Requirement ID | Business Rule(s) | Acceptance Criterion | Planned Verification Artifact / Test Case |
| :--- | :--- | :--- | :--- |
| `FR01`–`FR04` | — | `AC01` | `TC01` (SHA-256 raw checksum & seed=42 determinism test) |
| `FR05`–`FR07` | — | `AC02` | `TC02` (Row-conservation, quarantine & `cleaning.log` audit) |
| `FR08`, `FR14` | — | `AC03` | `TC03` (Oracle DDL, `.bad` file check & `ORA-00001/02290/02291` tests) |
| `FR09`–`FR12` | `BR01`–`BR07`, `BR09` | `AC04`, `AC06` | `TC04` (Python vs. Oracle view diff check & edge-case tests) |
| `FR13`, `FR15` | `BR08`, `BR09` | `AC07` | `TC05` (`SP_GENERATE_STOCK_ALERTS` idempotency & `MINUS` query) |
| `FR16`, `FR18` | `BR02`–`BR09` | `AC08` | `TC06` (Power BI Import refresh, visual check & 4-page PDF export) |
| `FR17` | — | `AC09` | `TC07` (4 PNG chart generation & `flake8` lint check) |
| `FR19` | `BR01`–`BR09` | `AC05` | `TC08` (10-SKU independent manual ROP audit table) |
| `FR20`, `NFR04`, `NFR06`, `NFR09` | — | `AC10`–`AC12` | `TC09` (Dictionary coverage, timing benchmark & 20-item checklist) |

---

## 11. Final Deliverables Checklist (20 Reconciled Artifacts)

Every artifact below maps 1:1 to the project master requirements and `AC12`:

1. **`docs/problem_statement.md`** — Finalized problem statement, measurable objectives, business questions, scope, and success criteria.
2. **`docs/project_synopsis.md` (and PDF)** — One-page academic project synopsis and six-week plan.
3. **`docs/srs_v2_final.md` (and PDF)** — This finalized IEEE-style Software Requirements Specification (v2.0).
4. **`docs/data_dictionary.md`** — Complete column-level schema, data types, units, constraints, and provenance definitions.
5. **`docs/er_star_schema.png`** — Visual Entity-Relationship / Dimensional Star Schema diagram.
6. **`config/expected_schema.json` & `data/raw/README_DATASET_SOURCE.md`** — Raw Kaggle dataset source documentation, licence record, expected schema, and SHA-256 checksums (preserving original file unmodified).
7. **`src/generate_synthetic_data.py`** — Fixed-seed (`seed = 42`) Python generator for synthetic warehouses, suppliers, inventory snapshots, and purchase orders.
8. **`src/clean_and_transform.py` & `src/validate_cleaned_data.py`** — Auditable Python cleaning, quarantine routing, and pre-load validation scripts.
9. **`data/cleaned/*.csv` & `data/quarantine/quarantined_records.csv`** — Cleaned analytical datasets and separated quarantine file.
10. **`data/logs/cleaning.log` & `docs/data_quality_report.md`** — Machine-readable cleaning audit log and summary data-quality report.
11. **`src/kpi_and_charts.py` & `notebooks/exploratory_analysis.ipynb`** — Python KPI cross-validation script, exploratory notebook, and 4 saved PNG charts (`output/charts/*.png`).
12. **`sql/01_ddl_tables.sql` & `sql/02_load_data.sql`** — Oracle DDL schema (tables, keys, named constraints) and data-loading scripts.
13. **`sql/03_analytical_queries.sql` & `sql/04_views.sql`** — Oracle SQL analytical queries and standardized KPI/lead-time views.
14. **`sql/05_plsql_stock_alert_proc.sql` & `sql/06_export_views_to_csv.sql`** — Idempotent Oracle PL/SQL stock-alert stored procedure (`SP_GENERATE_STOCK_ALERTS`) and view-to-CSV export script.
15. **`docs/rop_manual_verification_10_skus.md`** — Independent manual calculation audit for 10 representative SKUs across all calculation layers.
16. **`powerbi/inventory_stockout_dashboard.pbix`** — Interactive Power BI Desktop dashboard built in Import mode from Oracle view CSV exports.
17. **`powerbi/detailed_dashboard_export.pdf`** — Complete 4-page PDF export of the Power BI dashboard.
18. **`docs/insights_summary.md`** — Executive and operational findings summary derived from actual executed outputs.
19. **`docs/test_cases_and_results.md`** — Executed test cases (`TC01`–`TC09`), constraint error proofs, `MINUS` query proofs, and timing measurements.
20. **`README.md`, GitHub Repository & `media/demo_video_link.txt`** — Complete GitHub repository with pinned `requirements.txt`, `.env.example`, setup guide, and recorded walkthrough video link.

---

## 12. Project Limitations and Future Scope

### 12.1 Project Limitations
1. **Fixed Lead-Time Assumption in Safety Stock:** Per `BR05`, $\text{SS} = 1.65 \times \sigma_D \times \sqrt{\text{LT}}$ models demand variability under a fixed mean lead time $\text{LT}$; supplier lead-time standard deviation ($\sigma_{\text{LT}}$) is analyzed descriptively rather than folded into a joint stochastic lead-time variance term.
2. **Censored Historical Demand:** Historical sales transactions reflect fulfilled units sold; periods where an item was already at zero stock may understate true unconstrained customer demand.
3. **Static Snapshot / Import Workflow:** Power BI Desktop operates on static CSV files exported from Oracle views rather than real-time streaming database connections.
4. **Synthetic Supply Attributes:** Warehouse, supplier, inventory balance, and purchase-order records are synthetically generated (`seed = 42`) to augment public retail sales data and therefore simulate enterprise supply-chain behavior.

### 12.2 Future Scope
1. Extend the safety-stock calculation to incorporate joint demand and lead-time variability ($\text{SS} = Z\sqrt{\text{LT}\cdot\sigma_D^2 + \text{ADD}^2\cdot\sigma_{\text{LT}}^2}$) and dynamic seasonal demand forecasting.
2. Integrate an Oracle On-Premises Data Gateway or automated Python ETL scheduler to refresh Power BI reports automatically.
3. Incorporate supplier minimum order quantities (MOQs), unit holding/ordering costs (EOQ), and inter-warehouse stock transfer recommendations.
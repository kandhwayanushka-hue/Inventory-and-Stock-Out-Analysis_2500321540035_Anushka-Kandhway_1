# Software Requirements Specification (SRS)
## Project: Inventory and Stock-Out Analysis System

**Document Version:** 1.0  
**Academic Context:** B.Tech Second-Year Data Analytics Project  
**Domain:** Operations, IT, and Supply Chain Management  
**Technology Stack:** Python (Pandas, NumPy, Matplotlib, Seaborn), Oracle SQL, Oracle PL/SQL, Power BI, GitHub  

---

## 1. Introduction and Purpose

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, architectural, and verification requirements for the **Inventory and Stock-Out Analysis System**. It serves as the authoritative technical baseline for developing, testing, and evaluating the end-to-end data analytics pipeline prior to implementation.

### 1.2 Document Conventions
* **Requirement Identifiers:** Functional requirements are prefixed with `FR` (e.g., `FR01`), non-functional requirements with `NFR` (e.g., `NFR01`), business rules with `BR` (e.g., `BR01`), and acceptance criteria with `AC` (e.g., `AC01`).
* **Modal Verbs:** *Shall* indicates a mandatory requirement; *should* indicates a recommended design target; *may* indicates an optional capability.
* **Formula Notation:** Mathematical definitions follow standard LaTeX notation and must be implemented identically across Python, Oracle SQL/PL/SQL, and Power BI.

### 1.3 Intended Audience
* **Student Developer:** Primary implementer responsible for data engineering, database scripting, dashboard creation, and verification.
* **Faculty Evaluators / Project Mentors:** Reviewers assessing technical rigor, data governance, database design, and analytical accuracy.
* **Simulated Operations Stakeholders:** Target consumers of stock alerts, replenishment lists, and Power BI executive views.

### 1.4 Project Scope
The proposed system will ingest a public Kaggle retail/sales dataset alongside a reproducible, fixed-seed synthetic supply-chain dataset, clean and audit anomalies in Python, persist structured records in Oracle Database, generate automated stock alerts via Oracle PL/SQL, and expose interactive analytics through Power BI.

---

## 2. Overall System Description

### 2.1 Product Perspective
The system is designed as a standalone, batch-oriented analytical pipeline connecting three processing tiers:
1. **Data Preparation & Exploratory Tier (Python):** Handles synthetic supply data generation, raw data profiling, deterministic cleaning, anomaly logging, and statistical visualization.
2. **Relational Storage & Alerting Tier (Oracle Database):** Enforces referential integrity via DDL constraints, exposes standardized KPI calculations through SQL views, and executes a PL/SQL stored procedure to detect and log stock-out risks.
3. **Presentation & Decision-Support Tier (Power BI):** Connects to the curated analytical layer to provide interactive filtering, trend exploration, supplier lead-time analysis, and exportable PDF reporting.

### 2.2 Product Functions Summary
* Reproducible generation of synthetic supplier, warehouse, inventory balance, and lead-time datasets using a fixed random seed.
* Auditable data cleaning for missing values, negative stock balances, and zero-sales SKUs without silent record deletion.
* Standardized calculation of Average Daily Demand ($\text{ADD}$), Safety Stock ($\text{SS}$), Reorder Point ($\text{ROP}$), and Stock Cover ($\text{days}$).
* Automated database alerting via Oracle PL/SQL for zero-stock and below-ROP items.
* Interactive Power BI dashboarding and manual 10-SKU calculation verification.

### 2.3 Operating Environment
* **Programming Environment:** Python 3.10+ with `pandas`, `numpy`, `matplotlib`, and `seaborn`.
* **Database Engine:** Oracle Database (e.g., Oracle XE 21c / 23ai Free or enterprise Oracle SQL/PL/SQL environment). SQLite, MySQL, or PostgreSQL shall not be substituted.
* **BI & Reporting:** Microsoft Power BI Desktop (`.pbix`) and Power BI Service for web deployment, plus PDF export capability.
* **Version Control:** Git and GitHub repository hosting all scripts, documentation, and verification artifacts.

---

## 3. Users and Stakeholders

| Role | Description | Key System Interactions |
| :--- | :--- | :--- |
| **Data Analyst / Student Developer** | Builds, tests, and maintains the end-to-end pipeline. | Executes Python scripts, runs Oracle DDL/DML/PL/SQL scripts, validates 10-SKU manual calculations, and publishes Power BI dashboards. |
| **Inventory / Supply Chain Manager** | Simulated primary business user monitoring stock health. | Reviews PL/SQL stock alerts, filters low-cover SKUs in Power BI, and prioritizes replenishment orders. |
| **Procurement / Vendor Analyst** | Simulated stakeholder evaluating supplier reliability. | Analyzes supplier lead-time averages and variability across product categories and warehouses. |
| **Academic Evaluator** | Reviews project completeness, methodology, and accuracy. | Inspects GitHub repository, SRS, data-quality logs, test results, live dashboard link, and demo video. |

---

## 4. Assumptions and Constraints

### 4.1 Assumptions
* **AS01 — Hybrid Data Representation:** Public Kaggle retail datasets provide historical sales transactions and product metadata, while fixed-seed Python scripts supply realistic supplier, warehouse, inventory-on-hand, and lead-time attributes.
* **AS02 — Standardized Time & Quantity Units:** Demand is measured in `units/day`, stock quantities in `units` (integers or standardized numeric units), and supplier lead times in `calendar days`.
* **AS03 — Batch Processing Cadence:** Inventory snapshots and sales histories are evaluated in discrete batch runs rather than real-time streaming transactions.
* **AS04 — Consistent Safety Stock Policy:** A single documented Safety Stock formula shall be applied uniformly across Python, Oracle SQL, and Power BI.

### 4.2 Constraints
* **CO01 — Mandatory Technology Stack:** The solution must strictly use Python, Pandas, NumPy, Matplotlib/Seaborn, Oracle SQL, Oracle PL/SQL, Power BI, and GitHub.
* **CO02 — No Silent Deletions:** Records with anomalies (negative stock, missing fields, zero sales) shall never be silently dropped; every cleaning rule and row-count change must be logged.
* **CO03 — Provenance & Licence Integrity:** Original Kaggle source files must remain unmodified in a dedicated raw directory, synthetic records must be explicitly tagged, and dataset licences/URLs must never be invented.
* **CO04 — Academic Scope:** System complexity must remain transparent, well-documented, and maintainable for a B.Tech second-year Data Analytics curriculum.

---

## 5. Functional Requirements

### 5.1 Hybrid Dataset Ingestion & Synthetic Data Generation
* **FR01 — Raw Kaggle Data Preservation:** The system shall store original downloaded Kaggle CSV files unaltered in a dedicated `data/raw/` directory and verify schema headers prior to processing.
* **FR02 — Fixed-Seed Synthetic Generation:** A Python script shall generate synthetic supplier, warehouse, initial inventory balance, and historical lead-time records using a documented fixed random seed (e.g., `seed = 42`) so identical outputs are reproduced on every execution.
* **FR03 — Synthetic Record Identification:** Every synthetic table or injected synthetic attribute shall include explicit provenance metadata (e.g., `data_source = 'SYNTHETIC'` and `is_synthetic = 1`) to distinguish synthetic data from Kaggle records.

### 5.2 Data Cleaning, Anomaly Handling & Quality Logging
* **FR04 — Missing Value Treatment:** The Python cleaning pipeline shall detect `NULL` or missing values across all columns, apply documented imputation or flagging rules (e.g., imputing median lead time per supplier or flagging missing product descriptions), and record exact counts in a cleaning log.
* **FR05 — Negative Stock Resolution:** The system shall identify records where `stock_on_hand < 0`, flag them with an anomaly status (`NEGATIVE_STOCK`), apply a documented business correction rule (e.g., clamping analytical stock to `0` while preserving `raw_stock_on_hand` for audit), and log every affected SKU.
* **FR06 — Zero-Sales Item Handling:** The system shall identify active SKUs with `total_units_sold = 0` over the observation window, retain them in the cleaned dataset, flag them as `ZERO_SALES`, and prevent division-by-zero errors during Stock Cover calculations.
* **FR07 — Data-Quality Audit Trail:** The Python pipeline shall output a machine-readable cleaning log and a structured Data-Quality Report summarizing pre-cleaning and post-cleaning row counts, null counts, duplicate checks, and anomaly counts.

### 5.3 Replenishment & Inventory KPI Calculations
* **FR08 — Average Daily Demand ($\text{ADD}$):** The system shall compute $\text{ADD}$ (`units/day`) for each product/warehouse combination over the defined observation window.
* **FR09 — Lead-Time & Variability Metrics:** The system shall compute mean supplier lead time ($\text{LT}$, in `days`) and lead-time variation (standard deviation $\sigma_{\text{LT}}$ and min–max range) per supplier and product.
* **FR10 — Safety Stock ($\text{SS}$) & Reorder Point ($\text{ROP}$):** The system shall compute Safety Stock (`units`) and Reorder Point using $\text{ROP} = (\text{ADD} \times \text{LT}) + \text{SS}$.
* **FR11 — Stock Cover Calculation:** The system shall compute Stock Cover (`days`) as available stock divided by $\text{ADD}$, returning `NULL` (or a designated non-numeric status label in reporting layers) when $\text{ADD} = 0$.
* **FR12 — Zero-Stock & Replenishment Classification:** The system shall classify every SKU into mutually exclusive stock health states: `ZERO_STOCK`, `REORDER_NEEDED` ($\text{Stock} \le \text{ROP}$), `HEALTHY` ($\text{Stock} > \text{ROP}$), or `NO_DEMAND` ($\text{ADD} = 0$).

### 5.4 Oracle Database Storage, Views & PL/SQL Alerting
* **FR13 — Relational / Star Schema Creation:** Oracle DDL scripts shall create normalized dimension and fact tables with explicit `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, and `CHECK` constraints.
* **FR14 — Cleaned Data Loading:** Oracle loading scripts (SQL*Loader control files or `INSERT` scripts) shall populate the Oracle schema from `data/cleaned/` without constraint violations.
* **FR15 — Analytical SQL Queries & Views:** Oracle SQL scripts shall define reusable database views (`CREATE OR REPLACE VIEW`) exposing SKU-level $\text{ADD}$, $\text{SS}$, $\text{ROP}$, Stock Cover, supplier lead-time statistics, and replenishment flags.
* **FR16 — PL/SQL Stock-Alert Procedure:** An Oracle PL/SQL stored procedure (e.g., `SP_GENERATE_STOCK_ALERTS`) shall scan current inventory against calculated $\text{ROP}$ thresholds, insert or update alert records in an `INVENTORY_ALERTS` table with severity levels (`CRITICAL_ZERO_STOCK`, `WARNING_BELOW_ROP`), timestamps, and recommended order quantities, and handle exceptions cleanly.

### 5.5 Visualization, Reporting & Verification
* **FR17 — Exploratory Python Visualizations:** A Python script shall generate and save static charts (Matplotlib/Seaborn) illustrating sales trends, stock status distribution, and supplier lead-time variation.
* **FR18 — Interactive Power BI Dashboard:** A Power BI report (`.pbix`) shall present KPI summary cards, zero-stock and replenishment tables, time-series sales trends, supplier lead-time comparisons, and slicers for warehouse, category, supplier, and stock status.
* **FR19 — Manual 10-SKU Verification Artifact:** The project shall include a documented verification table comparing manual spreadsheet/hand calculations against Python, Oracle SQL, and Power BI outputs for 10 representative products.

---

## 6. Non-Functional Requirements

* **NFR01 — Cross-Platform Formula Consistency:** Calculated values for $\text{ADD}$, $\text{SS}$, $\text{ROP}$, and Stock Cover shall match within a floating-point tolerance of $\pm 0.01$ units/days across Python, Oracle SQL views, and Power BI DAX measures.
* **NFR02 — Reproducibility:** Re-running the synthetic generator and cleaning scripts on a clean environment with the documented random seed shall produce byte-identical cleaned CSV outputs.
* **NFR03 — Data Integrity & Referential Enforcement:** Oracle database constraints shall reject orphan foreign keys, invalid negative lead times, and duplicate primary keys at load time.
* **NFR04 — Auditability & Traceability:** 100% of data transformations, cleaning rules, and synthetic assumptions shall be documented in the Data Dictionary and Data-Quality Log.
* **NFR05 — Usability & Readability:** SQL scripts, PL/SQL blocks, and Python modules shall include clear header comments, consistent snake_case naming conventions, and beginner-friendly explanations.
* **NFR06 — Query & Dashboard Performance:** Analytical SQL views and PL/SQL alert generation shall execute within 10 seconds on the project dataset, and Power BI visual interactions shall render within 3 seconds.

---

## 7. Input Data Requirements

### 7.1 Public Kaggle Sales & Product Dataset
* **Source:** Publicly accessible Kaggle retail/e-commerce/store sales dataset (exact dataset title, URL, download date, and licence to be recorded upon acquisition without fabrication).
* **Required Attributes:** Transaction/Order ID, Transaction Date, Product ID/SKU, Product Name/Category, Quantity Sold, and Unit Price (or Sales Amount).

### 7.2 Synthetic Supply-Chain Dataset (Python-Generated)
* **Source:** Generated via `src/generate_synthetic_data.py` with fixed random seed.
* **Required Entities & Attributes:**
  * **Suppliers:** `supplier_id`, `supplier_name`, `lead_time_days` (base/contracted), `reliability_rating`, `is_synthetic`.
  * **Warehouses:** `warehouse_id`, `warehouse_name`, `region`, `capacity_units`, `is_synthetic`.
  * **Inventory Snapshots:** `inventory_id`, `product_id`, `warehouse_id`, `supplier_id`, `stock_on_hand`, `on_order_qty`, `snapshot_date`, `is_synthetic`.
  * **Replenishment / Lead-Time History:** `po_id`, `supplier_id`, `product_id`, `order_date`, `receipt_date`, `actual_lead_time_days`, `is_synthetic`.

---

## 8. Output Requirements

| Output Category | Required Artifacts | Format |
| :--- | :--- | :--- |
| **Governance & Planning Docs** | Problem Statement, Project Synopsis, SRS, Data Dictionary, Insights Summary | Markdown / PDF / DOCX |
| **Data & Quality Artifacts** | Raw Datasets (`data/raw/`), Cleaned Datasets (`data/cleaned/`), Data-Quality Report & Log | `.csv`, `.log`, `.md` |
| **Python Codebase** | Synthetic Data Generator, Cleaning & Transformation Script, KPI & Chart Script, Jupyter Notebooks | `.py`, `.ipynb` |
| **Oracle Database Scripts** | DDL Table/Constraint Script, Data-Loading Script, Analytical Queries, Views, PL/SQL Alert Procedure | `.sql` |
| **Visuals & BI Deliverables** | ER/Star-Schema Diagram, Matplotlib/Seaborn PNG Charts, Power BI Dashboard, Detailed Dashboard PDF | `.png`, `.pbix`, `.pdf` |
| **Verification & Submission** | 10-SKU Manual ROP Verification, Test Cases & Results, README, GitHub Repo, Deployed Link, Demo Video | `.md`, URL, `.mp4`/link |

---

## 9. Business Rules and KPI Definitions

All layers (Python, Oracle SQL/PL/SQL, and Power BI) shall enforce the following standardized definitions:

* **BR01 — Observation Window ($T_{\text{days}}$):** Defined as the inclusive calendar day span between the minimum and maximum transaction dates in the cleaned sales dataset:
  $$T_{\text{days}} = (\text{Max\_Sale\_Date} - \text{Min\_Sale\_Date}) + 1$$
* **BR02 — Average Daily Demand ($\text{ADD}$):** Measured in `units/day`:
  $$\text{ADD} = \frac{\sum \text{Units\_Sold}}{T_{\text{days}}}$$
  *(For zero-sales items, $\sum \text{Units\_Sold} = 0$, therefore $\text{ADD} = 0.00\text{ units/day}$.)*
* **BR03 — Supplier Lead Time ($\text{LT}$):** Measured in `calendar days` as the mean actual lead time per supplier/product from historical replenishment logs:
  $$\text{LT} = \frac{1}{N} \sum_{i=1}^{N} \text{actual\_lead\_time\_days}_i$$
* **BR04 — Safety Stock ($\text{SS}$):** Measured in `units` using a documented service-level buffer rule (e.g., $\text{SS} = Z \times \sigma_D \times \sqrt{\text{LT}}$ at $95\%$ service level where $Z = 1.65$, or a fixed buffer policy documented uniformly across all layers).
* **BR05 — Reorder Point ($\text{ROP}$):** Measured in `units`:
  $$\text{ROP} = (\text{ADD} \times \text{LT}) + \text{SS}$$
* **BR06 — Stock Cover ($\text{SC}$):** Measured in `days`:
  $$\text{SC} = \begin{cases} \dfrac{\text{Cleaned\_Stock\_On\_Hand}}{\text{ADD}}, & \text{if } \text{ADD} > 0 \\ \text{NULL (No Demand)}, & \text{if } \text{ADD} = 0 \end{cases}$$
* **BR07 — Stock Status & Alert Classification:**
  1. If `cleaned_stock_on_hand = 0` (including records clamped from negative raw stock): Status = `ZERO_STOCK` (Alert Severity: `CRITICAL`).
  2. Else if `ADD = 0`: Status = `NO_DEMAND` (Alert Severity: `INFO / REVIEW_DEAD_STOCK`).
  3. Else if `cleaned_stock_on_hand <= ROP`: Status = `REORDER_NEEDED` (Alert Severity: `HIGH`).
  4. Else: Status = `HEALTHY` (No alert generated).

---

## 10. System Architecture

```text
+-----------------------------------------------------------------------------------+
| 1. DATA INGESTION & PYTHON ANALYTICS LAYER                                        |
|  [Kaggle Raw CSVs] + [Seeded Synthetic Generator (seed=42)]                       |
|         |                                                                         |
|         v                                                                         |
|  [clean_and_transform.py] ---> Logs every rule ---> [data/logs/cleaning.log]      |
|         |                                                                         |
|         +---> [data/cleaned/*.csv]                                                |
|         +---> [kpi_and_charts.py] ---> [Matplotlib/Seaborn PNGs + Python KPIs]    |
+-----------------------------------------------------------------------------------+
                                        |
                                        v
+-----------------------------------------------------------------------------------+
| 2. ORACLE DATABASE & PL/SQL AUTOMATION LAYER                                      |
|  [01_ddl_tables.sql] (Star/Relational Schema + PK/FK/Check Constraints)           |
|         |                                                                         |
|         v                                                                         |
|  [02_load_data.sql] ---> Populates DIM_PRODUCT, DIM_SUPPLIER, DIM_WAREHOUSE,      |
|                          FACT_SALES, FACT_INVENTORY, FACT_LEAD_TIME               |
|         |                                                                         |
|         +---> [04_views.sql] (VW_INVENTORY_KPI_SUMMARY, VW_SUPPLIER_LEAD_TIME)    |
|         +---> [05_plsql_stock_alert_proc.sql] ---> Populates [INVENTORY_ALERTS]   |
+-----------------------------------------------------------------------------------+
                                        |
                                        v
+-----------------------------------------------------------------------------------+
| 3. BUSINESS INTELLIGENCE & VERIFICATION LAYER                                     |
|  [Power BI Desktop (.pbix)] ---> Connects to Cleaned CSVs / Oracle Views          |
|         |                                                                         |
|         +---> Interactive Dashboard (KPIs, Trends, Lead-Time, Alerts)             |
|         +---> Deployed Power BI Service Web Link + Exported PDF Report            |
|         +---> 10-SKU Manual Audit & End-to-End Test Case Execution                |
+-----------------------------------------------------------------------------------+
```

---

## 11. Data Requirements

### 11.1 Logical Star / Relational Schema
* **`DIM_PRODUCT`:** `product_id` (PK), `product_name`, `category`, `sub_category`, `unit_price`, `data_source`, `is_synthetic`.
* **`DIM_SUPPLIER`:** `supplier_id` (PK), `supplier_name`, `contract_lead_time_days`, `reliability_tier`, `is_synthetic`.
* **`DIM_WAREHOUSE`:** `warehouse_id` (PK), `warehouse_name`, `city`, `region`, `capacity_units`, `is_synthetic`.
* **`FACT_SALES`:** `sale_id` (PK), `order_date`, `product_id` (FK), `warehouse_id` (FK), `quantity_sold`, `sales_amount`, `data_source`.
* **`FACT_INVENTORY`:** `inventory_id` (PK), `snapshot_date`, `product_id` (FK), `warehouse_id` (FK), `supplier_id` (FK), `raw_stock_on_hand`, `cleaned_stock_on_hand`, `anomaly_flag`, `is_synthetic`.
* **`FACT_LEAD_TIME`:** `receipt_id` (PK), `supplier_id` (FK), `product_id` (FK), `order_date`, `delivery_date`, `actual_lead_time_days`, `is_synthetic`.
* **`INVENTORY_ALERTS`:** `alert_id` (PK), `alert_generated_at`, `product_id` (FK), `warehouse_id` (FK), `supplier_id` (FK), `current_stock`, `reorder_point`, `stock_cover_days`, `alert_severity`, `recommended_order_qty`, `alert_status`.

### 11.2 Naming & Type Standards
* All database identifiers and CSV column headers shall use `lower_snake_case` (in CSV/Python) mapped cleanly to Oracle `UPPER_SNAKE_CASE`.
* Monetary and rate metrics ($\text{ADD}$, $\text{SS}$, $\text{ROP}$, Stock Cover) shall use `NUMBER(12, 2)` in Oracle and `float64` rounded to 2 decimal places in Python/Power BI.

---

## 12. Acceptance Criteria

Each major feature shall be verified against the following measurable criteria before marking the project complete:

| Feature ID | Feature Area | Measurable Acceptance Criteria |
| :--- | :--- | :--- |
| **AC01** | **Raw & Synthetic Data Governance** | `data/raw/` contains unmodified Kaggle source files; running `generate_synthetic_data.py` twice produces `0` differing bytes across generated CSVs; 100% of synthetic rows contain `is_synthetic = 1`. |
| **AC02** | **Python Data Cleaning & Logging** | `clean_and_transform.py` executes with exit code `0`; `0` rows are silently deleted (`raw_count == cleaned_count + documented_quarantine_count`); `cleaning.log` explicitly records exact counts of nulls imputed, negative stocks clamped, and zero-sales SKUs flagged. |
| **AC03** | **Cross-Layer Formula Parity** | Across all SKUs—and verified explicitly on **10 manually audited products**—$\text{ADD}$, $\text{SS}$, $\text{ROP}$, and Stock Cover differ by $\le 0.01$ between manual calculation, Python output, Oracle SQL views, and Power BI DAX measures. |
| **AC04** | **Zero-Sales & Edge-Case Safety** | Querying and rendering SKUs with `stock = 0`, `raw_stock < 0`, and `total_sales = 0` produces `0` division-by-zero runtime errors across Python, Oracle SQL, PL/SQL, and Power BI. |
| **AC05** | **Oracle Schema & Constraints** | `01_ddl_tables.sql` creates all 7 tables with primary keys, foreign keys, and check constraints with `0` ORA- errors; test insertion of an orphan `product_id` or negative `actual_lead_time_days` is rejected by Oracle constraints. |
| **AC06** | **PL/SQL Stock-Alert Procedure** | Executing `SP_GENERATE_STOCK_ALERTS` populates `INVENTORY_ALERTS` with `100%` of SKUs where `cleaned_stock_on_hand <= ROP` or `cleaned_stock_on_hand = 0`, and `0` healthy SKUs (`cleaned_stock_on_hand > ROP` and `> 0`). |
| **AC07** | **Python Charts & Power BI Dashboard** | At least 4 Matplotlib/Seaborn PNG charts are generated cleanly; Power BI `.pbix` opens without broken data links, renders all KPI cards and slicers, exports cleanly to PDF, and is accessible via a working deployed link. |
| **AC08** | **Repository & Documentation Completeness** | GitHub repository contains all 20 required artifacts listed in the project scope, including actual executed test outputs (with zero fabricated results) and a working demo video link. |

---

## 13. Limitations

1. **Synthetic Supply Attributes:** Because public Kaggle sales datasets rarely contain proprietary warehouse bin counts or vendor lead-time logs, supplier and inventory attributes are synthetically generated and therefore reflect simulated operational patterns rather than a specific real-world company's ERP ledger.
2. **Static Batch Snapshot:** The system evaluates inventory risk against a fixed historical snapshot rather than continuous real-time point-of-sale (POS) or warehouse management system (WMS) event streams.
3. **Stationary Demand Assumption:** The classical Reorder Point formula ($\text{ROP} = \text{ADD} \times \text{LT} + \text{SS}$) assumes relatively steady average daily demand over the chosen analysis window and does not incorporate machine-learning seasonal forecasting or promotional uplift modeling.
4. **Single-Echelon Replenishment Scope:** Calculations evaluate stock cover and reorder points per warehouse-product pair without modeling multi-warehouse transshipments, minimum order quantity (MOQ) price breaks, or supplier capacity caps.
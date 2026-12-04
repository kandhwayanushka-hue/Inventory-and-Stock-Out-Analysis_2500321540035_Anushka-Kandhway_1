# Reconciliation — my built implementation vs your **real** `SRS_Final_v2`

**Answer to "have you added these files?": NO — now added.** Your 9 artifacts are
copied verbatim (original filenames) into `docs/originals/` (committed; no
secrets; PDFs/docx preserved; `supply-chain-data-set-metadata.json` preserved).

## Authoritative originals (added)
`docs/originals/software_requirements_specification_srs.md` (v1.0),
`docs/originals/software_requirements_specification_srs_v2_0_inventory_and_stock_out_analysis_system.md` (**v2.0 Finalized Baseline `SRS_Final_v2`**),
`docs/originals/SRS Review Inventory and Stock-Out Analysis System.pdf`,
`docs/originals/SRS Review Inventory and Stock-Out Analysis System.docx`,
`docs/originals/Oracle Database Design Review (P7) Inventory and Stock-Out Analysis.docx`,
`docs/originals/p7_database_design_and_er_diagram.md`,
`docs/originals/data_dictionary_inventory_and_stock_out_analysis_system.md`,
`docs/originals/reports_p4b_integration_summary_report.md`,
`docs/originals/supply-chain-data-set-metadata.json`.

## Honest status
- My `docs/P3_SRS_Final_v2.md`, `docs/P7_database_design.md`, `docs/data_dictionary.md`,
  `reports/p4b_integration_summary_report.md` are **my reconstructed** versions.
  **They are NOT identical to your originals.** I did **not** silently overwrite
  mine, nor claim they match. **Your `SRS_Final_v2` + real P7 + real data
  dictionary + your P4B report should be treated as source of truth.**
- **My Oracle implementation is working + Oracle==Python verified**, but **on my
  own simpler schema**, NOT yet on your exact SRS-v2 schema. So my earlier
  "parity" claim is scoped to my schema.
- I have **not** rebuilt/silently renamed my schema to match; **need your go-ahead.**

## Key discrepancies found (mine → your SRS v2 requires)
1. **Oracle naming:** mine `lower_snake_case` `products/sales/inventory/purchase_orders/
   warehouses/suppliers/stock_alerts/dim_date` → SRS **`UPPER_SNAKE_CASE`**;
   `DIM_DATE/DIM_PRODUCT/DIM_WAREHOUSE/DIM_SUPPLIER/BRIDGE_PRODUCT_SUPPLIER/
   FACT_SALES/FACT_INVENTORY/FACT_PURCHASE_ORDERS/INVENTORY_ALERTS/ALERT_EXECUTION_LOG`;
   CSV `lower_snake_case`→1:1 `UPPER_SNAKE_CASE`. (Oracle itself folds case; but
   names differ.)
2. **Precision:** mine `NUMBER(18,4)` → SRS **`NUMBER(14,4)`** + `%.4f` + round-2 display only.
3. **Products:** mine `products(product_id,data_source,is_synthetic)` → SRS
   `DIM_PRODUCT(PRODUCT_NAME NOT NULL, CATEGORY NOT NULL, SUB_CATEGORY, UNIT_PRICE>0 …)`.
   **BUT my `retail_store_inventory.csv` has no stable per-product name/category/
   price** (they're transaction-level). Need to confirm your actual Kaggle source
   (see Kaggle section) before claiming those columns.
4. **ADD denominator:** mine `total/observed_days` → SRS **BR02 `ADD=total/T_days`**,
   `T_days=(max-min sale_date)+1`; **σD across ALL T_days calendar days, zero-fill
   non-sale days**; `TRUNC(order_date)`. 
5. **σD edge:** mine `sigma_status=INSUFFICIENT_DATA` → SRS **`N<2 → σD=0.0000
   COALESCE → SS=0`** (σ_D not NULL for D; σ_LT `N<2→NULL` separately).
6. **Negative stock:** mine `current_stock>=0` + **quarantine** invalid negatives →
   SRS **`raw_stock_on_hand` preserved + `cleaned_stock_on_hand=0` `NEGATIVE_STOCK_CLAMPED`**.
7. **`current_stock`** mine → SRS `raw_stock_on_hand` + `cleaned_stock_on_hand`; SC uses `cleaned`.
8. **`units_sold`** mine `>=0` + keep 360 zero-sales → SRS `FACT_SALES.QUANTITY_SOLD`
   **`>0` `CHK_SALES_QTY_POS`** + `quantity_sold<=0/NULL → quarantine INVALID_SALES_QTY`,
   while **SKU-level `ADD=0 → NO_DEMAND` retained** + **σD zero-fill**. (Confirm intent.)
9. **Column names:** mine `lead_time_days`,`avg_daily_demand`,`safety_stock`,`reorder_point`,
   `alert_type`,`needs_replenishment`,`stock_alerts`,`current_stock`,`on_order_qty`,
   `sale_id`,`po_number`,`is_synthetic` → SRS `CONTRACT_LEAD_TIME_DAYS`,`ADD_VALUE`,
   `SAFETY_STOCK`,`REORDER_POINT`,`ALERT_CLASSIFICATION`,`ADD`,`INVENTORY_ALERTS`,
   `CURRENT_STOCK`,`ON_ORDER_QTY`,`SALE_ID`,`PO_ID`,`quantity_sold`,… (honest drift).
10. **Lead time `LT`:** mine assigned `lead_time_days` → SRS **BR04 `LT=mean actual
    lead time` from `FACT_PURCHASE_ORDERS`, fallback `CONTRACT_LEAD_TIME_DAYS`**;
    **σ_LT** sample for reporting (`N<2→NULL`); `ACTUAL_LEAD_TIME_DAYS`. *(Core SS
    formula `1.65·σD·√LT`, `ROP=ADD·LT+SS`, `Z=1.65`, fixed-LT, sample σD, 4-dp,
    locked labels `NO_DEMAND/CRITICAL_ZERO_STOCK/WARNING_BELOW_ROP/HEALTHY`, precedence
    all AGREE.)*
11. **Stock-alerts output:** mine `stock_alerts` inserts **ALL 4** labels → SRS **FR15/AC07
    `INVENTORY_ALERTS` only `CRITICAL_ZERO_STOCK`+`WARNING_BELOW_ROP`**, excludes
    `NO_DEMAND`+`HEALTHY`; **`MERGE`** idempotent on `(PRODUCT_ID,WAREHOUSE_ID,SNAPSHOT_DATE)`;
    **`ALERT_EXECUTION_LOG`**; `ALERT_CLASSIFICATION CHECK`; `CHK_ALERT_*`.
12. **`recommended_order_qty`:** mine simplified `MAX(0,CEIL(ROP-current_stock))` → SRS
    **BR09 `max(0, ceil(ROP + ADD·7 − (Current_Stock + on_order_qty)))`**, `CEIL`, 7-day review. *(not built in my Oracle.)*
13. **`DIM_DATE`:** mine `date_id,full_date,day,…` → SRS `DATE_KEY,FULL_DATE,CALENDAR_YEAR,
    CALENDAR_QUARTER,MONTH_NUM,MONTH_NAME,WEEK_OF_YEAR,DAY_OF_WEEK,IS_WEEKEND Y/N`. *(mark Date Table.)*
14. **`BRIDGE_PRODUCT_SUPPLIER`, `ALERT_EXECUTION_LOG`, `raw_stock…`.** *(not in my schema.)*
15. **Quarantine:** mine per-rule `data/quarantine/<table>_<rule>.csv` → SRS single
    `data/quarantine/quarantined_records.csv` + `quarantine_reason` + `data/logs/cleaning.log` +
    `raw==cleaned+quarantined`. *(mine logs + per-rule; adjust.)*
16. **File/folder names** (SRS §11 **20-item** checklist vs my reconstructed list):
    `docs/problem_statement.md`, `docs/project_synopsis.md`, `docs/srs_v2_final.md`,
    `docs/data_dictionary.md`, `docs/er_star_schema.png`, `docs/rop_manual_verification_10_skus.md`,
    `docs/test_cases_and_results.md`, `docs/insights_summary.md`,
    `config/expected_schema.json`, `data/raw/README_DATASET_SOURCE.md`, `data/raw/<kaggle>`,
    `data/cleaned/*.csv`, `data/quarantine/quarantined_records.csv`, `data/oracle_exports/*.csv`,
    `src/ingest_and_validate_raw.py`, `src/generate_synthetic_data.py`, `src/clean_and_transform.py`,
    `src/validate_cleaned_data.py`, `src/kpi_and_charts.py`,
    `sql/01_ddl_tables.sql`, `sql/02_load_data.sql`, `sql/03_analytical_queries.sql`,
    `sql/04_views.sql`, `sql/05_plsql_stock_alert_proc.sql`, `sql/06_export_views_to_csv.sql`,
    `output/charts/chart_01..04_*.png` (300 DPI), `powerbi/inventory_stockout_dashboard.pbix`,
    `powerbi/detailed_dashboard_export.pdf`, `README.md`.
    **My names differ** (`src/01_*`,`01b`,`02`,`03`,`sql/01_create_tables`,`02_…`,`03_…`,`04_…`,
    `05_…`,`07_create_views`,`08_stock_alert_procedure`,`docs/P3_SRS_Final_v2`,`docs/P7…`,…).
    **One final checklist** = real §11. 
17. **Power BI source/names:** mine `data/powerbi_exports`,`v_*`,`v_stock_alerts_table` →
    SRS `data/oracle_exports/*.csv`, `VW_INVENTORY_KPI_SUMMARY`,`VW_SUPPLIER_LEAD_TIME`,
    `INVENTORY_ALERTS`,`DIM_*`, `powerbi/inventory_stockout_dashboard.pbix`,
    `powerbi/detailed_dashboard_export.pdf`. **Same locked rules + DAX intent.**
18. **4 charts:** mine names/150dpi → SRS `chart_01_monthly_sales_trend`,`chart_02_stock_status_distribution`,
    `chart_03_supplier_lead_time_variation`,`chart_04_stock_cover_vs_rop`, **300 DPI**, `output/charts/`.
19. **Misc SRS:** `NO_DEMAND` informational + excluded from `INVENTORY_ALERTS`; `σLT`; `PRODUCT_NAME`;
    `unit_price` imputation (`IMPUTED_PRICE`); `actual_lead_time_days→contract` (`IMPUTED_LEAD_TIME`);
    `UNIT_PRICE`/`SALES_AMOUNT`; `CHK_*` names; `ALERT_STATUS OPEN/ACKNOWLEDGED/RESOLVED`;
    `seed=42`; `lineterminator='\n'`; `%.4f`; `expected_schema.json`; flake8; exit codes;
    `ALERT_EXECUTION_LOG`. *(Python `np.random.default_rng(42)` used.)*

## Kaggle — now reconcile honestly (no invented licence)
- **My repo raw:** `data/raw/.../retail_store_inventory.csv`, **73,100×15**, SHA-256
  `c7b601…00046`, **untouched**, **licence previously UNKNOWN.** (Your P4B original uses same name + hash.)
- **SRS FR01** wants `data/raw/Retail_Transaction_Dataset.csv` **or verified equivalent**.
- **`docs/originals/supply-chain-data-set-metadata.json`** is a **DIFFERENT Kaggle dataset**
  (`name="supply chain data set"`, `.xlsx`, creator **shiva iyer** / `shivaiyer129`,
  Kaggle `…/datasets/shivaiyer129/supply-chain-data-set/versions/1`,
  **`license = Community Data License Agreement - Sharing - Version 1.0 (CDLA-Sharing-1.0)`,
  `https://cdla.io/sharing-1-0/`**, `isAccessibleForFree=true`, 705.337 KB zip, `.xlsx`).
  **That licence applies to THAT dataset, NOT my `retail_store_inventory.csv`.** 
- **Cannot assert my `retail_store_inventory.csv` == `Retail_Transaction_Dataset.csv`
  == `supply-chain-data-set`.** **Which Kaggle dataset is your project's actual
  source?** + which `LICENSE` file? My `retail_store_inventory.csv` licence remains
  **UNKNOWN**; raw kept local + gitignored + checksum. **CDLA-Sharing-1.0 from
  `supply-chain-data-set-metadata.json` is recorded but NOT applied to my other dataset.**
- Nothing invented. Raw Kaggle not modified.

## What I did / didn't change
- **Added originals verbatim; did NOT delete my reconstructions; did NOT silently
  rename my working Oracle; did NOT rebuild.** No silent scope change. 
- **No fabricated results; my Oracle execution evidence stays scoped to my schema.**

## Recommendation + confirm
**Treat `docs/originals/…SRS_Final_v2…md` as source of truth.** Before aligning, confirm:
1. **Actual Kaggle dataset + licence file** (name + `LICENSE` + sha256).
2. **Naming target:** adopt `UPPER_SNAKE_CASE` + `DIM_*`/`FACT_*`/`INVENTORY_ALERTS`/`ALERT_EXECUTION_LOG`/`BRIDGE_PRODUCT_SUPPLIER` + `NUMBER(14,4)` + real `P7`?
3. **ADD=total/T_days + σD zero-fill full window** vs my observed_days?
4. **`quantity_sold>0` quarantine + keep NO_DEMAND** vs my `units_sold>=0` + keep 360 zero-sales?
5. **Negative stock `NEGATIVE_STOCK_CLAMPED`→0** vs my quarantine?
6. **`LT=mean actual from POs + contract fallback` + σ_LT** vs assigned `lead_time_days`?
7. **`INVENTORY_ALERTS` CRITICAL+WARNING only + `MERGE` + `ALERT_EXECUTION_LOG` + `recommended_order_qty` BR09**?
8. **Single `quarantined_records.csv` + `cleaning.log` + `raw==cleaned+quarantined`.**
9. **SRS §11 20-item checklist + exact filenames** (`srs_v2_final`, `sql/01_ddl_tables…06`, `output/charts/chart_01..04` 300dpi, `powerbi/inventory_stockout_dashboard.pbix`, `…/detailed_dashboard_export.pdf`, `config/expected_schema.json`, `src/ingest_and_validate_raw`…)?

**Say which to adopt and I'll rework my SQL/Python/naming + re-verify on real Oracle + re-push.** Until then, originals are added + my working version kept + conflicts listed (not hidden).

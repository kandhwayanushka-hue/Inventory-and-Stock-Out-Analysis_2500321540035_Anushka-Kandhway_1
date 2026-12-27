# Project Decisions (locked) â€” single source for formulas + alerts + governance

Derived from the supplied ChatGPT/Gemini chats + Claude cross-review. These
override any conflicting earlier wording. Consistent across **Python**,
**Oracle SQL/PL/SQL**, **Power BI DAX**. (Full extraction: `docs/chat_analysis.md`.)

## Formulas (no intermediate rounding; store >= 4 dp; round only for display)
- `SS  = 1.65 * sigma_D * sqrt(LT)` â€” safety stock. **Z = 1.65.**
- `ROP = ADD * LT + SS` â€” reorder point. Units; `ROP = (ADD*LT)+SS`.
- `ADD = total_units_sold / observed_days`; observed days = days with a sales
  record; **zero-sales days included in denominator**; **ADD=0 -> NO_DEMAND**.
- `sigma_D` = **SAMPLE** stddev of daily units sold; zero-sales days included;
  **N < 2 -> sigma NULL + sigma_status=INSUFFICIENT_DATA -> sigma=0 -> SS=0.**
  Python `ddof=1`; Oracle `STDDEV_SAMP`; Power BI `STDEV.S`. (Oracle reserved
  word `ADD` -> column `avg_daily_demand`.)
- `LT` = `supplier.lead_time_days` (days); **fixed-LT inside SS**; lead-time
  variability analysed separately; invalid/missing LT -> SS=0.
- `stock_cover_days = current_stock / ADD`; **ADD=0 -> NULL (NO_DEMAND)**, not infinite.
- Display rounding: 4 dp. Store unrounded.
- `recommended_order_qty` (SRS BR09): `MAX(0, CEIL(ROP + ADD*7 - (current_stock + on_order_qty)))`, CEIL, 7-day review, 0 for HEALTHY/NO_DEMAND; no silent auto-ordering (PL/SQL writes alerts, does not place orders).
  PL/SQL writes alerts only, does not place orders.)

## Alert precedence + exact labels (evaluated in this order)
```
ADD = 0                                   -> NO_DEMAND            (informational)
ADD > 0 AND current_stock = 0             -> CRITICAL_ZERO_STOCK
ADD > 0 AND current_stock <= ROP          -> WARNING_BELOW_ROP
otherwise                                 -> HEALTHY
```
Boundary `current_stock = ROP` => `WARNING_BELOW_ROP` (`<=`). Negative stock is
invalid data: quarantined (P6) + Oracle `CHECK current_stock >= 0`; not produced
by the alert rule. `NO_DEMAND` never counts as a stock-out.

## Grain
Reorder point + alerts at **product_id x warehouse_id**. Product-level views aggregate.

## Data governance
- Original raw **Kaggle + synthetic raw never modified**; verified SHA-256 before/after.
- **Nothing silently deleted**; invalid rows -> `data/quarantine/` + `reports/data_cleaning_log.csv`.
- Provenance `data_source` + `is_synthetic` (+`warehouse_is_synthetic`); synthetic **seed 42**.
- **Oracle SQL/PLSQL** (not SQLite/MySQL). Consistent `lower_snake_case`.
- Power BI source locked; no fabricated results/links; **NOT EXECUTED** statuses honest.
  Supplied PBIP converted to `powerbi/inventory_stockout_dashboard.pbix` in Power BI
  Desktop 2.161.851.0 (2026-12-27): 6 tables, 12 supplied KPI measures verified vs
  cleaned CSVs, 1 blank report page; full 4-page report/ROP-alert DAX not built
  (`reports/pbix_conversion_report.md`).

## Reproducible pipeline order
```
python src/01_generate_synthetic_data.py
python src/01b_integrate_data.py
python src/02_clean_and_kpis.py
python src/03_analysis_and_charts.py
python -m unittest discover -s tests -v
# then in Oracle SQL Developer:
#   sql/01_create_tables.sql -> 02_create_constraints.sql -> 03_create_sequences.sql
#   -> 04_load_data.sql -> 05_verify_data.sql -> 07_create_views.sql
#   -> 08_stock_alert_procedure.sql -> EXEC sp_generate_stock_alerts;
#   -> 06_analysis_queries.sql -> export views to CSV -> Power BI (Import mode)
```

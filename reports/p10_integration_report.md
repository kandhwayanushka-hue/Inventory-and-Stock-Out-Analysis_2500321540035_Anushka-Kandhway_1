# P10 — Integration & Validation Report

Honest status. Python layers verified by execution; **Oracle official sign-off in
your DB is pending** (disposable Oracle 21c XE evidence exists); **Power BI Desktop
execution is limited to PBIX conversion + data checks (2026-12-27)** — the full
4-page report/ROP-alert DAX is NOT built. Test cases:
`reports/p10_validation_test_cases.csv`; PBIX evidence:
`reports/pbix_conversion_report.md`.

## Consistency checks
- **Column names/types:** `docs/data_dictionary.md` vs `sql/01_create_tables.sql`
  vs `data/cleaned/*.csv` vs `v_*` views vs Python mirror exports — aligned
  (`lower_snake_case`; `avg_daily_demand`; `lead_time_days`; `current_stock`;
  `on_order_qty`; `safety_stock`; `reorder_point`; `sigma_d`; `sigma_status`;
  `alert_type`; provenance). **Oracle `ADD` reserved avoided.**
- **Calculation parity (Python == Oracle == DAX logic):** same shared
  `src/inventory_calc.py` for Python; Oracle `sql/07_create_views.sql` mirrors
  exactly (sample `STDDEV_SAMP`, N<2, NVL sigma 0, fixed LT, no rounding, 4-dp
  display); DAX design mirrors (`STDEV.S`). **Python PASS (35 tests); Oracle
  disposable-container verified (official sign-off pending); Power BI supplied 12
  KPI DAX verified vs Python/CSV; ROP/alert DAX NOT built.**
- **Alert parity:** locked precedence + exact labels in `inventory_calc`,
  `v_inventory_reorder`, `sp_generate_stock_alerts`, DAX. Python PASS; SQL verified
  on disposable container; Power BI ROP/alert DAX NOT built/tested.
- **Foreign keys:** P4B 8-check PASS (0 null/orphan) + Oracle CHECK/FK; verify `sql/05`. PASS (staging); Oracle NOT EXECUTED.
- **Missing/duplicate/invalid:** P6 quarantine + log + Oracle CHECK. PASS (Python); Oracle NOT EXECUTED.
- **Power BI fields:** views expose required columns; mirror exports match names.
  Supplied PBIP/PBIX uses `cleaned_*` names (6 tables, 12 KPI measures) and was
  converted to PBIX; data/DAX values verified for those 12 measures. `v_*`-based
  4-page report/ROP/alert measures are NOT built in Power BI.
- **SRS vs implementation:** no silent scope change; reconcile remaining instructor items in `docs/P18_final_audit.md`.

## Errors requiring correction before P12 (honest)
1. Run Oracle `sql/*.sql`, load, run `05_verify_data`, confirm counts +
   `MINUS`, run `07/08`, run `06`; compare numeric parity vs Python + manual 10.
2. Power BI: the supplied PBIP is converted to `powerbi/inventory_stockout_dashboard.pbix`
   (6 tables, 12 supplied KPI measures, 1 blank page; 12 KPIs verified vs cleaned
   CSVs). Still build report visuals/ROP-alert DAX, export a real PDF and claim
   results only after they exist.
3. Confirm Kaggle licence before pushing raw (currently gitignored; NOT asserted).
4. Confirm instructor deliverable list vs `docs/P18_final_audit.md`.

## P10 status
Python/calculation/data-quality: **PASS**. Oracle: disposable Oracle 21c XE
verified, official user-DB sign-off pending. Power BI: PBIX converted from supplied
PBIP + 12 supplied KPI DAX values verified vs cleaned CSV/Python; full 4-page
report/ROP-alert dashboard **NOT EXECUTED**. No fabricated results.

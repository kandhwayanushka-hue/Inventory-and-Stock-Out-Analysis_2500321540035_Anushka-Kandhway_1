# P10 — Integration & Validation Report

Honest status. Python layers verified by execution; **Oracle + Power BI parity
NOT EXECUTED** in this environment (no Oracle server; no Power BI; Docker down).
No test marked PASS without evidence. Test cases: `reports/p10_validation_test_cases.csv`.

## Consistency checks
- **Column names/types:** `docs/data_dictionary.md` vs `sql/01_create_tables.sql`
  vs `data/cleaned/*.csv` vs `v_*` views vs Python mirror exports — aligned
  (`lower_snake_case`; `avg_daily_demand`; `lead_time_days`; `current_stock`;
  `on_order_qty`; `safety_stock`; `reorder_point`; `sigma_d`; `sigma_status`;
  `alert_type`; provenance). **Oracle `ADD` reserved avoided.**
- **Calculation parity (Python == Oracle == DAX logic):** same shared
  `src/inventory_calc.py` for Python; Oracle `sql/07_create_views.sql` mirrors
  exactly (sample `STDDEV_SAMP`, N<2, NVL sigma 0, fixed LT, no rounding, 4-dp
  display); DAX mirrors (`STDEV.S`). **Python PASS (35 tests); Oracle NOT EXECUTED.**
- **Alert parity:** locked precedence + exact labels in `inventory_calc`,
  `v_inventory_reorder`, `sp_generate_stock_alerts`, DAX. Python PASS; SQL/DAX NOT EXECUTED.
- **Foreign keys:** P4B 8-check PASS (0 null/orphan) + Oracle CHECK/FK; verify `sql/05`. PASS (staging); Oracle NOT EXECUTED.
- **Missing/duplicate/invalid:** P6 quarantine + log + Oracle CHECK. PASS (Python); Oracle NOT EXECUTED.
- **Power BI fields:** views expose required columns; mirror exports match names. NOT EXECUTED.
- **SRS vs implementation:** no silent scope change; reconcile remaining instructor items in `docs/P18_final_audit.md`.

## Errors requiring correction before P12 (honest)
1. Run Oracle `sql/*.sql`, load, run `05_verify_data`, confirm counts +
   `MINUS`, run `07/08`, run `06`; compare numeric parity vs Python + manual 10.
2. Build Power BI; verify DAX parity; produce PBIX/PDF; don't claim until done.
3. Confirm Kaggle licence before pushing raw (currently gitignored; NOT asserted).
4. Confirm instructor deliverable list vs `docs/P18_final_audit.md`.

## P10 status
Python/calculation/data-quality: **PASS**. Cross-layer Oracle + Power BI
execution: **NOT EXECUTED**. No fabricated results.

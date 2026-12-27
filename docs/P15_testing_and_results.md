# P15 — Testing & Test Results

Honest policy: **no test marked PASS without actual execution evidence.**
`NOT EXECUTED` otherwise. SQLite never used. **Oracle official sign-off in your
DB is still pending; Power BI Desktop execution is limited to PBIX conversion +
data/KPI checks (full dashboard NOT built/executed).**

## Python — EXECUTED + PASS
- `tests/test_inventory_calc.py`, `python -m unittest discover -s tests -v`
- **35 tests, OK**; evidence `reports/p15_testing/python_test_results.txt`.
- Also: pipeline runs end-to-end; **raw Kaggle SHA-256 before==after**;
  **8 FK checks PASS**; **0 orphans/nulls**; quarantine evidence; **manual ROP
  check for 10** (`docs/rop_manual_verification_10_skus.md`); KPI summary
  `reports/python_kpi_summary.json`.
- Full pipeline test case table: `reports/p15_testing/P15_test_cases.csv`.

## Covered cases (locked checklist)
zero demand (ADD=0->NO_DEMAND) · zero stock (CRITICAL_ZERO_STOCK when ADD>0) ·
**negative stock (invalid->quarantine + CHECK; raw test)** · **missing safety
stock (raw NULL kept+flagged; computed SS not fabricated; SS=0 if sigma
unavailable)** · missing values · **duplicates (quarantine keep first)** ·
**fewer than two demand observations (N<2 -> sigma NULL/INSUFFICIENT_DATA ->
SS=0)** · stock below ROP · stock above ROP · boundary `stock=ROP` · alert
precedence · sample sigma ddof=1 · Z=1.65 · no intermediate rounding · 4-dp
display · LT invalid · NO_DEMAND precedence. PO invalid `receipt<order`
quarantine · received<=ordered · ordered>0. FK orphan=0 · MINUS checks ·
provenance. (See CSV + Python results.)

## Oracle SQL / PL/SQL — NOT EXECUTED (no Oracle server in env)
Scripts authored + order documented; `sql/05_verify_data.sql`,
`06_analysis_queries.sql`, `08_stock_alert_procedure.sql`. **Expected results
separated from actual; actual = NOT EXECUTED.** Run in Oracle SQL Developer;
verify parity vs Python `docs/rop_manual_verification_10_skus.md` + KPIs; then
P10. Do not mark PASS until run. (No Oracle client; Docker daemon down.)

## Power BI — PARTIAL: PBIX conversion/data verified; full dashboard NOT EXECUTED
- **Executed (2026-12-27, Power BI Desktop 2.161.851.0):** supplied PBIP loaded from
  a normalized temporary working copy (repo PBIP left verbatim; direct open failed
  with `Missing required artifact 'model.bim'`), six tables refreshed, saved as
  `powerbi/inventory_stockout_dashboard.pbix` (2,054,294 bytes; SHA-256
  `a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da`), reopened in a
  fresh Desktop process.
- **Verified:** 6 tables row counts match `data/cleaned/` (399 / 20 / 71 / 73,100 /
  20 / 731); 12 supplied KPI measures present and DAX results match cleaned
  CSVs/Python (Net Sales 494,971,374.9485; units 9,975,582; records 73,100; POs 71;
  ordered 7,802; received 3,315; etc.); 9 user-defined relationships + 5 Desktop
  auto date/time relationships = 14; report has 1 blank page (`Inventory Overview`,
  1280×720, 0 visuals).
- **NOT EXECUTED / not present:** full 4-page report, visuals/slicers, ROP/safety-
  stock/alert DAX measures, actual PBIX dashboard screenshots, publish. No full
  Power BI dashboard PASS is claimed. Evidence: `reports/pbix_conversion_report.md`,
  `reports/pbix_verification.json`, `reports/pbip_inspection.md`.

## P10 integration & validation
`reports/p10_integration_report.md`, `reports/p10_validation_test_cases.csv`;
honest NOT EXECUTED for cross-layer Oracle parity; Python/Python checks PASS.

## Honesty
No fabricated test results; no claimed official Oracle pass or full Power BI
dashboard pass; NOT EXECUTED used wherever not actually run. Power BI results are
limited to the PBIX conversion and the 12 supplied KPI data checks documented in
`reports/pbix_conversion_report.md`.

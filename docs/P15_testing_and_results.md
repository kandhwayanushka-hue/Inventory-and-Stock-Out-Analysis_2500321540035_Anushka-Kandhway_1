# P15 — Testing & Test Results

Honest policy: **no test marked PASS without actual execution evidence.**
`NOT EXECUTED` otherwise. SQLite never used. **Oracle + Power BI not executed
in this environment.**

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

## Power BI — NOT EXECUTED (no Power BI in env)
Dashboard testing checklist in `docs/P12/13`; honest. Build + verify; no claimed pass.

## P10 integration & validation
`reports/p10_integration_report.md`, `reports/p10_validation_test_cases.csv`;
honest NOT EXECUTED for cross-layer Oracle parity; Python/Python checks PASS.

## Honesty
No fabricated test results; no claimed Oracle/Power BI run; NOT EXECUTED used.

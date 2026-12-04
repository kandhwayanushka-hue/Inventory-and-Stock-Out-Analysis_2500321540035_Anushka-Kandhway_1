# Test Cases & Results (P15) — honest

**No fabricated results.** Only statuses with evidence are PASS; rest `NOT EXECUTED`.
Stamped: Git commit `1298141`, run `reports/p15_testing/python_test_results.txt`,
timestamps in reports. **(commit hash current at generation; verify.)**

## Python — EXECUTED + PASS
`python -m unittest discover -s tests -v` → **Ran 35 tests … OK.** Evidence
`reports/p15_testing/python_test_results.txt`. Table `reports/p15_testing/P15_test_cases.csv`.
Covers: zero demand→NO_DEMAND, zero stock→CRITICAL, **negative stock invalid→quarantine**(+raw test),
**missing safety stock**(raw NULL kept+flagged; computed not fabricated; SS=0 if σ unavailable),
**missing values**, **duplicates**, **N<2 → σ NULL→0→SS=0**, **stock below ROP**, **stock above ROP**,
**boundary `stock=ROP`→WARNING**, alert precedence + exact labels, **sample σ ddof=1**, **Z=1.65**,
no intermediate rounding, **4-dp display**, LT invalid, `recommended_order_qty`. + PO invalid
(receipt<order→quarantine, received<=ordered, ordered>0), FK orphan=0, raw sha256 unchanged, seed-42 reproducible.
**Pipeline executed end-to-end**; **8 FK checks PASS**; P4B→P6 real counts; **Oracle==Python parity on disposable Oracle 21c XE** (`reports/p8_oracle_execution_report.md`).

## Real Oracle execution (disposable Oracle 21c XE; NOT your DB; NOT production sign-off)
- clean rebuild `00→01→02→03`, SQL*Loader **0 rejected**, `05` no `ORA-`, `06`, `07`, `08`, `EXEC`.
- `sp_generate_stock_alerts inserted=399 [HEALTHY=238,WARNING=161]`, `alert_execution_log=SUCCESS`, `recommended_order_qty`, procedure **No errors**.
- counts `731/20/20/8/73100/399/71/399`. 
- **Official P8/P9/P10/P15 in YOUR Oracle + `ORA-00001/02290/02291` negative tests + `MINUS` + `set timing` + `.bad` empty: NOT EXECUTED** (no fabricated pass).

## Power BI — NOT EXECUTED
Dashboard testing checklist `docs/P12/13`, `docs/P15`. Build + verify; no claimed pass.

## Detail
`docs/P15_testing_and_results.md`, `reports/p15_testing/`, `reports/p10_*`, `reports/p8_oracle_execution_report.md`, `reports/p9_analysis_report.md`. **No fabricated PASS; NOT EXECUTED where not run.**

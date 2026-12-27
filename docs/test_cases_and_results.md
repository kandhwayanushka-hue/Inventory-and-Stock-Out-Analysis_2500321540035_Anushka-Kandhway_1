# Test Cases & Results (P15) — honest

**No fabricated results.** Only statuses with evidence are PASS; rest `NOT EXECUTED`.
Python evidence: run recorded in `reports/p15_testing/python_test_results.txt`
(stamped at commit `1298141`). Notebook evidence: executed 2026-12-27, timestamp
and hashes in `reports/notebook_validation.json`. **No Power BI execution/PASS.**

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

## Notebook — EXECUTED + PASS (working copy, 2026-12-27)
- User-supplied `Inventory_Analysis_Dashboard_Full.ipynb` was unexecuted; verbatim original in `docs/originals/`.
- Working copy `notebooks/exploratory_analysis.ipynb` (CSV path resolution adapted only) executed against `data/cleaned/`: **9/9 code cells, 6 embedded figures, 0 errors**.
- Outputs verified: Net Sales `₹494,971,374.95`, units `9,975,582`, sales rows `73,100`, avg price `₹55.14`, current stock `862,403`, POs `71`, ordered `7,802`, received `3,315`; PO-status table and row counts match `cleaned_*.csv` / `dim_date.csv`. Matches KPI text in the supplied notebook PDF and dashboard PDF.
- Evidence: `reports/notebook_validation.md`, `reports/notebook_validation.json`, embedded outputs in the notebook.
- **Not covered by this notebook:** ROP/safety-stock calculations, Oracle, Power BI.

## Power BI — NOT EXECUTED
Dashboard testing checklist `docs/P12/13`, `docs/P15`. Build + verify; no claimed pass.
User-supplied Power BI dashboard PDF (`powerbi/detailed_dashboard_export.pdf`, 3 pages), 11 supplied visual PNGs (`powerbi/visuals/`), and the editable PBIP project (`powerbi/Inventory_analysis_dashboard/`; static text/JSON inspection only in `reports/pbip_inspection.md`) are included. Opening/refreshing the PBIP in Power BI Desktop, `.pbix`/DAX parity/refresh testing are **NOT EXECUTED**; PBIX missing. PBIP structure/JSON validity checks passed as static inspection (22 files; 6 CSVs SHA-256 identical to `data/cleaned/`).

## Detail
`docs/P15_testing_and_results.md`, `reports/p15_testing/`, `reports/p10_*`, `reports/p8_oracle_execution_report.md`, `reports/p9_analysis_report.md`. **No fabricated PASS; NOT EXECUTED where not run.**

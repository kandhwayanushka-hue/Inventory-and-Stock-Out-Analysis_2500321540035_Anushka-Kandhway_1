# Test Cases & Results (P15) — honest

**No fabricated results.** Only statuses with evidence are PASS; rest `NOT EXECUTED`.
Python evidence: run recorded in `reports/p15_testing/python_test_results.txt`
(stamped at commit `1298141`). Notebook evidence: executed 2026-12-27, timestamp
and hashes in `reports/notebook_validation.json`. **Power BI: PBIX conversion +
data checks only; the full dashboard is NOT built/executed.**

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

## Power BI — PARTIAL (conversion/data checks only); full dashboard NOT EXECUTED
Dashboard testing checklist `docs/P12/13`, `docs/P15`; the 4-page report/slicers/
ROP-alert tests are **NOT EXECUTED** and no full PASS is claimed.

**PBIX conversion — DONE (2026-12-27).** The supplied PBIP (as-supplied copy is not
loadable in Desktop 2.161.851.0; a temporary normalized copy was used — see
`reports/pbix_conversion_report.md`) loaded/refreshed in Power BI Desktop 2.161.851.0
and was saved as `powerbi/inventory_stockout_dashboard.pbix` (2,054,294 bytes;
SHA-256 `a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da`).
Reopened from disk in a fresh Desktop process:
- **PASS** — PBIX opens; 6 tables with row counts matching `data/cleaned/`
  (399 / 20 / 71 / 73,100 / 20 / 731).
- **PASS** — 12 supplied KPI measures present; DAX results match cleaned CSVs/Python
  (Net Sales `494,971,374.9485` → ₹494,971,374.95; units 9,975,582; records 73,100;
  POs 71; ordered qty 7,802; received qty 3,315; etc.; full table in report).
- **Observed** — 9 user-defined relationships from the PBIP + 5 Desktop auto date/time
  relationships (hidden local date tables) = 14 in model metadata.
- **Known limits** — report is the supplied **1 blank page** (`Inventory Overview`,
  1280×720, 0 visuals); no ROP/safety-stock/stock-cover/alert measures; no actual
  PBIX dashboard screenshots; no publish; official Oracle sign-off pending.

Other supplied artifacts: Power BI dashboard PDF (`powerbi/detailed_dashboard_export.pdf`,
3 pages, ReportLab; not a PBIX export), 11 visual PNGs (`powerbi/visuals/`; not PBIX
screenshots), and the editable PBIP (`powerbi/Inventory_analysis_dashboard/`, verbatim;
static text/JSON inspection in `reports/pbip_inspection.md`: 22 files, 6 CSVs SHA-256
identical to `data/cleaned/`).

## Detail
`docs/P15_testing_and_results.md`, `reports/p15_testing/`, `reports/p10_*`, `reports/p8_oracle_execution_report.md`, `reports/p9_analysis_report.md`. **No fabricated PASS; NOT EXECUTED where not run.**

# P18 — Final Project Audit (honest)

Compare actual artifacts vs `project_context.md`, `docs/P3_SRS_Final_v2.md`, the
authoritative `docs/originals/` SRS v2, and the single consistent checklist.
**No claim COMPLETE without evidence.** Statuses: **COMPLETE** / **INCOMPLETE** /
**NOT APPLICABLE**. (P10/P15-P18 + P11/P14 are project-proposed labels;
P11 Streamlit + P14 Excel **skipped**.)

## Status summary
| Phase | Artifact | Status | Evidence / gap |
|---|---|---|---|
| P1 | problem statement | COMPLETE (reconstructed) | `docs/P1_problem_statement.md` / `docs/problem_statement.md`; verify vs instructor |
| P2 | synopsis | COMPLETE (reconstructed) | `docs/P2_project_synopsis.md` / `docs/project_synopsis.md`; verify |
| P3 | SRS Final v2 | COMPLETE (reconstructed, internally consistent) | `docs/P3_SRS_Final_v2.md` + `docs/srs_v2_final.md`; authoritative user SRS in `docs/originals/`; reconciliation `docs/reconciliation_srs_v2.md` |
| P4 | dataset selection + synthetic + provenance + seed | COMPLETE | `docs/P4_*`, `src/01*`; raw sha256; **Kaggle licence UNKNOWN** |
| P4B | combined uncleaned + 8 FK + report | COMPLETE | `data/raw/combined`, `reports/p4b_*` |
| P6 | cleaning + quarantine + data-quality + rules | COMPLETE (Python) | `data/cleaned`, `data/quarantine`, `reports/p6_*`, `docs/P6_cleaning_rules.md`, `reports/data_cleaning_log.csv`, `data/logs/cleaning_log.csv` |
| P7 | DB design + Mermaid ER + norm + Oracle | COMPLETE | `docs/P7_database_design.md`, `docs/data_dictionary.md`, `docs/er_star_schema.mmd` (PNG not rendered) |
| P8 | Oracle DDL/constraints/seq/load/verify | INCOMPLETE | `sql/01..05` authored; **executed on a disposable Oracle 21c XE test container** (`reports/p8_oracle_execution_report.md`); **your Oracle sign-off pending** |
| P9 | SQL analysis + views + PL/SQL + manual ROP10 | INCOMPLETE | `sql/06..08`, `docs/rop_manual_verification_10_skus.md`, `reports/p9_analysis_report.md`; disposable Oracle 21c XE verified `HEALTHY=238/WARNING_BELOW_ROP=161`; **your Oracle sign-off pending** |
| P10 | integration + validation + test cases | INCOMPLETE | `reports/p10_*`; Python PASS; Oracle parity on disposable container; **Power BI verification pending** |
| P11 | Streamlit | NOT APPLICABLE | skipped |
| P12 | Power BI dashboard | INCOMPLETE | `docs/P12*`, `powerbi/visuals/` (11 user-supplied PNGs), `powerbi/Inventory_analysis_dashboard/` (**supplied PBIP**: 6 tables, 9 relationships, 12 KPI measures, 1 blank page; inspected as text, **not Desktop-verified**), mirror CSVs; **PBIX NOT built; no full report visuals, PBIX screenshots or DAX parity** |
| P13 | dashboard PDF + deployment | INCOMPLETE (PDF + PBIP supplied; PBIX/deploy pending) | `powerbi/detailed_dashboard_export.pdf` is the user-supplied **Power BI dashboard PDF** (3 pages; ReportLab producer; KPI/PO text matches cleaned data); `powerbi/Inventory_analysis_dashboard/Inventory_analysis_dashboard.pbip` is the supplied editable PBIP (`reports/pbip_inspection.md`); `docs/P13*`; **no PBIX, no PBIX screenshots/DAX parity, no published link** |
| P14 | Excel route | NOT APPLICABLE | skipped |
| P15 | testing + results | INCOMPLETE | **Python PASS (35/35)**; **notebook executed 9/9 cells, 6 embedded figures** (`reports/notebook_validation.md`); disposable Oracle 21c XE verified; **Power BI NOT EXECUTED**; official user-DB PASS pending |
| P16 | README + data dictionary + user guide + ER + notebook | COMPLETE | `README.md`, `docs/*`, `docs/data_dictionary.md`, `docs/P7*`, `notebooks/exploratory_analysis.ipynb` + notebook PDF, `notebooks/README.md` |
| P17 | GitHub + demo + .gitignore + no secrets + reproducible | INCOMPLETE | repo connected + pushed; no secrets; raw-Kaggle gitignored (licence unknown); **demo script `docs/demo_script.md` provided, demo video link missing**; verify remote |
| P18 | final audit | COMPLETE (this doc) | honest |

## User-supplied files added 2026-12-27
- `notebooks/exploratory_analysis.ipynb` — executed working copy of
  `Inventory_Analysis_Dashboard_Full.ipynb` (paths adapted only; original preserved
  in `docs/originals/`). 9/9 code cells executed, 6 figures embedded, 0 errors.
- `notebooks/Inventory_Analysis_Notebook_Full.pdf` — user-supplied 2-page notebook
  PDF export; verified content matches executed notebook + cleaned CSVs.
- `powerbi/detailed_dashboard_export.pdf` — user-supplied **Power BI dashboard PDF**
  (3 pages; PDF producer ReportLab; original name
  `Inventory_Analysis_Dashboard_Updated.pdf` preserved in `docs/originals/`).
  KPI/PO text verified against cleaned CSVs. Recorded as the submitted dashboard
  PDF deliverable. Note: SRS FR18 describes a 4-page export; confirm with the
  instructor whether an extra page is needed.
- `powerbi/visuals/` — 11 PNGs (7 charts + 4 KPI cards, 180 DPI metadata) extracted
  verbatim from user-supplied `Inventory_Dashboard_Visuals_Full.zip` (original zip
  in `docs/originals/`). Supplied chart/KPI visuals, not screenshots of a `.pbix`.
- `powerbi/Inventory_analysis_dashboard/` — editable **Power BI Project (PBIP)**
  extracted from supplied `Inventory_analysis_dashboard_PBIP.zip` (original zip
  preserved in `docs/originals/`; SHA-256 `bb94ace2…fd0b69`). 22 files, 8,419,453
  bytes: `.pbip` entry; 6 CSVs in `Data/` **SHA-256 identical to `data/cleaned/`**;
  TMDL semantic model with 6 tables, 9 relationships, 12 KPI measures; report with
  **1 blank page** (`Inventory Overview`). `pDataFolder` must be pointed at the local
  `Data` path before Refresh. **Text/JSON inspection only**
  (`reports/pbip_inspection.md`); not opened in Power BI Desktop. **Not a `.pbix`**;
  no visual containers, no ROP/safety-stock/alert measures.
- `docs/originals/Inventory_analysis_dashboard_PBIP.zip` — verbatim original zip.

## Missing / incomplete (prioritized work remaining)
1. **Power BI P12 + P13:** open the supplied PBIP in Power BI Desktop (`pDataFolder`
   → refresh), add report visuals/ROP/alert measures, build the 4 pages, then
   **Save As** `powerbi/inventory_stockout_dashboard.pbix`, verify DAX parity,
   capture actual PBIX screenshots, and (optional) publish only if a real
   account/link exists. The dashboard PDF, 11 visual PNGs and editable PBIP are
   already supplied; confirm whether the 3-page PDF needs a 4th page for SRS FR18.
   (`docs/P12/13`, `reports/pbip_inspection.md`.)
2. **Run Oracle P8/P9/P10 in your Oracle** and record official PASS: counts, `.bad`
   empty, ORA-00001/02290/02291 negative proofs, `MINUS`, `set timing`, parity vs
   Python, manual ROP10; disposable-container evidence exists in
   `reports/p8_oracle_execution_report.md` but is not your DB sign-off.
3. **Kaggle licence + owner verification** before any raw redistribution; keep raw
   gitignored until confirmed. Actual dataset source/licence unresolved.
4. **SRS-v2 full alignment decision:** current working schema/names/formulas were
   kept as verified; full rename/recalc to exact SRS v2 (UPPER_SNAKE_CASE,
   `DIM_*`/`FACT_*`, `ADD=T_days`, zero-fill sigma, single quarantine, BR09 in
   Oracle, etc.) not applied — see `docs/reconciliation_srs_v2.md`.
5. **Reconcile official instructor deliverable list + AC** and confirm acceptance.
6. **Demo video link** (`media/demo_video_link.txt` absent) and PBIX screenshots;
   `docs/demo_script.md` provided.
7. **`docs/er_star_schema.png`** not rendered (Mermaid `.mmd` exists).

## Naming-convention audit
`lower_snake_case` tables/columns; `combined_*_uncleaned.csv`; `cleaned_*.csv`;
`data/raw|raw/combined|synthetic|cleaned|quarantine|powerbi_exports|oracle_exports`;
`data/raw/kaggle/retail_store_inventory.csv`; `data/raw/kaggle/archive.zip`
(renamed from `archive (6).zip`, contents untouched); `src/01_*`, `01b_*`,
`02_*`, `03_*`, `inventory_calc.py`; `sql/01..08`; `docs/P1/P2/P3_SRS_Final_v2/
P4/P6/P7/P12/P13/P15/P18` plus SRS-named copies; `reports/p4b_*`, `p6_*`, `p9_*`,
`p10_*`, `p15_testing`, `notebook_validation.*`; `notebooks/exploratory_analysis.ipynb`,
`notebooks/Inventory_Analysis_Notebook_Full.pdf`; `powerbi/detailed_dashboard_export.pdf`,
`powerbi/visuals/*.png`, `powerbi/Inventory_analysis_dashboard/` (supplied PBIP);
original `project_context.md`; user originals in `docs/originals/`. **No 0-byte
files; no secrets.**

## Honesty confirmations
- No invented dataset sources/licences; no invented Kaggle stats (verified or
  marked unknown); no invented test PASS; no claimed Power BI PBIX build; no claimed
  Power BI Desktop open/refresh; no claimed published link; the submitted 3-page
  Power BI dashboard PDF, 11 supplied visual PNGs and editable PBIP are recorded as
  supplied artifacts (not a `.pbix`, not PBIX screenshots, not Desktop-verified); no
  fabricated business insights; raw Kaggle byte-identical (sha256); no silent data
  deletion; quarantine + log; seed 42; no SQLite; provenance retained.

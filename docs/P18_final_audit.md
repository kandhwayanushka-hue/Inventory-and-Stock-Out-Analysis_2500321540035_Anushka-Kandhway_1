# P18 — Final Project Audit (honest)

Compare actual artifacts vs `project_context.md`, `docs/P3_SRS_Final_v2.md`, the
authoritative `docs/originals/` SRS v2, and the single consistent checklist.
**No claim COMPLETE without evidence.** Statuses: **COMPLETE** / **INCOMPLETE** /
**NOT APPLICABLE**. (P10/P15-P18 + P11/P14 are project-proposed labels;
P11 Streamlit + P14 Excel **skipped**.) Detailed status report:
`reports/project_status_report.md` / `reports/project_status_report.pdf`.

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
| P10 | integration + validation + test cases | INCOMPLETE | `reports/p10_*`; Python PASS; Oracle parity on disposable container; **Power BI PBIX conversion/data + 12 KPI DAX checks done; full report/ROP DAX pending** |
| P11 | Streamlit | NOT APPLICABLE | skipped |
| P12 | Power BI dashboard | INCOMPLETE | `docs/P12*`, `powerbi/visuals/` (11 user-supplied PNGs), `powerbi/Inventory_analysis_dashboard/` (supplied PBIP, verbatim), and **`powerbi/inventory_stockout_dashboard.pbix`** (**PBIX converted from the PBIP in Power BI Desktop 2.161.851.0** on 2026-12-27; reopened: 6 tables, 12 supplied KPI measures with DAX values matching cleaned CSVs, 9 user-defined relationships + 5 Desktop auto date/time relationships, **1 blank page / 0 visuals**; `reports/pbix_conversion_report.md`); **no 4-page report visuals, no ROP/safety-stock/alert measures, no PBIX dashboard screenshots, no published link** |
| P13 | dashboard PDF + deployment | INCOMPLETE (PBIX converted; report/export/deploy pending) | `powerbi/detailed_dashboard_export.pdf` is the user-supplied **Power BI dashboard PDF** (3 pages; ReportLab producer; KPI/PO text matches cleaned data; not exported from the PBIX); `powerbi/inventory_stockout_dashboard.pbix` is the converted PBIX (1 blank page, 12 KPI measures; `reports/pbix_conversion_report.md`); `docs/P13*`; **no 4-page report/ROP-measure DAX, no actual PBIX dashboard screenshots, no published link** |
| P14 | Excel route | NOT APPLICABLE | skipped |
| P15 | testing + results | INCOMPLETE | **Python PASS (35/35)**; **notebook executed 9/9 cells, 6 embedded figures** (`reports/notebook_validation.md`); disposable Oracle 21c XE verified; **Power BI: PBIX conversion/open + 12 supplied KPI DAX values match cleaned CSVs** (`reports/pbix_conversion_report.md`); **full report/ROP/alert DAX not built or tested; official user-DB PASS pending** |
| P16 | README + data dictionary + user guide + ER + notebook | COMPLETE | `README.md`, `docs/*`, `docs/data_dictionary.md`, `docs/P7*`, `notebooks/exploratory_analysis.ipynb` + notebook PDF, `notebooks/README.md` |
| P17 | GitHub + demo + .gitignore + no secrets + reproducible | COMPLETE | repo connected + pushed; no secrets; raw-Kaggle gitignored (licence unknown); **demo script `docs/demo_script.md` + two user-supplied demo videos in `media/` (`media/README.md`) hosted on Google Drive; `media/demo_video_link.txt` records both links, verified downloadable and byte-identical to local files (2026-12-27); other project gaps remain tracked under P8/P9/P10/P12/P13/P15** |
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
  **1 blank page** (`Inventory Overview`). `pDataFolder` defaults to
  `C:\Inventory_analysis_dashboard\Data`. **Repo copy left verbatim**; as supplied it
  did not open in Power BI Desktop 2.161.851.0 (`Missing required artifact
  'model.bim'`), so a temporary normalized working copy was loaded/refreshed
  (`reports/pbip_inspection.md`, `reports/pbix_conversion_report.md`). **Not a
  `.pbix`**; no visual containers, no ROP/safety-stock/alert measures.
- `powerbi/inventory_stockout_dashboard.pbix` — **PBIX converted from the supplied
  PBIP in Power BI Desktop 2.161.851.0** (2026-12-27; 2,054,294 bytes; SHA-256
  `a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da`). Reopened
  from disk in a fresh Desktop process: 6 tables (row counts match
  `data/cleaned/`), 12 supplied KPI measures (DAX results match cleaned CSVs/Python),
  9 user-defined relationships (+5 Desktop auto date/time relationships = 14 model
  relationships), **1 blank report page** (1280×720, 0 visuals). Imported data is
  embedded; re-point `pDataFolder` on another machine before Refresh. No report
  visuals or ROP/alert measures. Evidence: `reports/pbix_conversion_report.md`,
  `reports/pbix_verification.json`.
- `docs/originals/Inventory_analysis_dashboard_PBIP.zip` — verbatim original zip.
- `media/Inventory_Stockout_Analysis_Repo_Demo.mp4` — user-supplied **demo video**
  (presentation/slide-style walkthrough, not a screen recording; 00:01:09.97,
  1280×720, 30 fps, H.264, no audio, 484,377 bytes; SHA-256
  `00e78d3b36e1c89046db2202e1e433e1cd95f4234178a2d3edca6c77f974f9a3`; original
  also in `docs/originals/`). 8 visible numbered slides (`02`–`09`), black
  intro/tail; observed text overlap on the summary slide (~56–63 s). Details:
  `media/README.md`.
- `media/Inventory_Analysis_Dashboard_Demo.mp4` — user-supplied **demo video**
  (presentation/slide-style dashboard walkthrough, not a screen recording;
  00:00:42.00, 1280×720, 25 fps, H.264, no audio, 291,654 bytes; SHA-256
  `fb80cbd7f9684f47a9e1acac58b12e11eee99bc5a695e8a51af97096d3e118ac`; original
  also in `docs/originals/`). 6 slides, using supplied dashboard figures/visuals;
  not a recording of the converted PBIX. Hosted on Google Drive (links supplied
  2026-12-27 and verified downloadable/byte-identical): dashboard
  <https://drive.google.com/file/d/1-JNbR2yrR_UFwVKGZTrXHmZdmy5MMOOx/view?usp=sharing>,
  repo <https://drive.google.com/file/d/1NVIaAeAT8Wi9-WbGs2A3mdfQHyyPyMCQ/view?usp=sharing>;
  recorded in `media/demo_video_link.txt`.

## Missing / incomplete (prioritized work remaining)
1. **Power BI P12 + P13 remaining:** the PBIX is now converted
   (`powerbi/inventory_stockout_dashboard.pbix`: 6 tables, 12 supplied KPI measures,
   1 blank page; `reports/pbix_conversion_report.md`). Still needed: add report
   visuals/pages and ROP/safety-stock/alert DAX measures, build the 4 pages, export
   a real 4-page PDF, capture actual PBIX dashboard screenshots, and (optional)
   publish only if a real account/link exists. The dashboard PDF, 11 visual PNGs and
   editable PBIP are already supplied; confirm whether the 3-page PDF needs a 4th
   page for SRS FR18. (`docs/P12/13`, `reports/pbip_inspection.md`,
   `reports/pbix_conversion_report.md`.)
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
6. **Actual PBIX dashboard screenshots** (converted PBIX page is blank; none
   captured/committed). Demo videos exist locally and are hosted on Google Drive
   with links recorded in `media/demo_video_link.txt` and verified byte-identical
   (both are slide-style videos, not screen recordings of Power BI Desktop/PBIX);
   `docs/demo_script.md` provided. (`media/README.md`.)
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
`powerbi/inventory_stockout_dashboard.pbix` (converted PBIX), `powerbi/visuals/*.png`,
`powerbi/Inventory_analysis_dashboard/` (supplied PBIP); `reports/pbix_conversion_report.md`,
`reports/pbix_verification.json`; `media/Inventory_Stockout_Analysis_Repo_Demo.mp4`,
`media/Inventory_Analysis_Dashboard_Demo.mp4`, `media/README.md`,
`media/demo_video_link.txt`; original `project_context.md`; user originals in
`docs/originals/`. **No 0-byte files; no secrets.**

## Honesty confirmations
- No invented dataset sources/licences; no invented Kaggle stats (verified or
  marked unknown); no invented test PASS; the PBIX is an actual Power BI Desktop
  2.161.851.0 save from a normalized temp copy of the supplied PBIP — only its
  verified contents are claimed (6 tables, 12 KPI measures, 9 user-defined + 5 auto
  date relationships, 1 blank page); no claimed report visuals, ROP/alert DAX, PBIX
  dashboard screenshots, published link or PDF export from the PBIX; the submitted
  3-page Power BI dashboard PDF, 11 supplied visual PNGs and editable PBIP are
  recorded as supplied artifacts (not PBIX screenshots); no fabricated business
  insights; the two `media/` demo videos are user-supplied slide-style
  walkthroughs with no audio, recorded honestly as not being screen recordings of
  Power BI Desktop/PBIX; their hosted Google Drive links are the user-supplied
  links verified to download byte-identically to the local files; raw Kaggle
  byte-identical (sha256); no silent data deletion; quarantine + log; seed 42; no
  SQLite; provenance retained.

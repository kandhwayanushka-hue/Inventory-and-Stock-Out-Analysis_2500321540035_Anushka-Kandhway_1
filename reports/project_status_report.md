# Project Status & Completion Report

**Project:** Inventory and Stock-Out Analysis (B.Tech 2nd year, Operations / IT / Supply Chain)  
**Repository:** <https://github.com/kandhwayanushka-hue/Inventory-and-Stock-Out-Analysis_2500321540035_Anushka-Kandhway_1>  
**Branch:** `main`  
**Status date:** 2026-12-27  
**Baseline commit documented:** `c25c395204e319d4551ced86123f1b02365b785b` (this report is added in the next commit)

> **Overall status: SUBSTANTIALLY COMPLETE AND PUSHED, BUT NOT FULLY COMPLETE
> AGAINST THE SRS.** All supplied artifacts are preserved, documented and pushed,
> and the Python/notebook/Oracle-disposable/PBIX-conversion checks are evidenced.
> The remaining gaps are the 4-page Power BI report build (visuals + ROP/alert DAX
> measures), PBIX screenshots, a Power BI-exported 4-page PDF, an optional published
> Power BI link, official Oracle sign-off, and Kaggle licence verification.
> No PASS or result is claimed without evidence.

---

## 1. Executive summary

| Area | Status | Summary |
|---|---|---|
| Python pipeline + tests | **PASS** | Full pipeline runs reproducibly; **35/35 unit tests PASS** |
| Notebook | **DONE** | Executed **9/9 code cells**, **6 embedded figures**, 0 errors |
| Oracle SQL / PL-SQL | **EXECUTED ON DISPOSABLE CONTAINER; OFFICIAL SIGN-OFF PENDING** | Executed on a disposable Oracle 21c XE test container with no ORA/SP2/PLS errors; must be re-run in the user's Oracle |
| Power BI PBIX | **CONVERTED; REPORT INCOMPLETE** | Real PBIX saved in Power BI Desktop 2.161.851.0; 6 tables, 12 supplied KPI measures verified, **1 blank page / 0 visuals**, no ROP/alert DAX |
| Supplied dashboard PDF | **SUPPLIED (3 pages)** | Separate user-supplied PDF; not exported from the PBIX; SRS mentions a 4-page export (confirm) |
| Demo videos | **SUPPLIED + HOSTED LINKS VERIFIED** | Two slide-style videos, no audio; Google Drive links verified byte-identical to local files |
| GitHub repository | **PUSHED** | Working tree clean; local `main` == `origin/main` at baseline `c25c395` |
| SRS full compliance | **INCOMPLETE** | See Section 5 for remaining gaps |

---

## 2. Verified results and evidence

### 2.1 Data and KPIs (Python + cleaned CSVs)

- Original raw Kaggle `retail_store_inventory.csv` preserved untouched; SHA-256
  `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468`.
- Hybrid synthetic supply-chain layer generated with documented seed **42**;
  provenance columns `data_source` / `is_synthetic` retained.
- No SQLite used. No silent data deletion; invalid records quarantined with logs.
- Raw Kaggle files are intentionally **gitignored** because the licence is unknown.

| KPI / metric | Value |
|---|---:|
| Sales transactions | 73,100 |
| Units sold | 9,975,582 |
| Net sales value | ₹494,971,374.95 (DAX unrounded 494,971,374.9485) |
| Average selling price | 55.1351082079343 |
| Average discount | 10.0095075239398% |
| Current stock quantity | 862,403 |
| Stock on order | 24,236 |
| Inventory records (`product × warehouse`) | 399 |
| Products | 20 |
| Warehouses | 20 |
| Suppliers | 8 |
| Purchase orders | 71 |
| Ordered quantity (purchase orders) | 7,802 |
| Received quantity (purchase orders) | 3,315 |
| Total ordered units (sales table) | 8,041,327 |
| Alert rows: `HEALTHY` | 238 |
| Alert rows: `WARNING_BELOW_ROP` | 161 |
| Alert rows: `CRITICAL_ZERO_STOCK` / `NO_DEMAND` | 0 / 0 |

Evidence: `reports/python_kpi_summary.json`, `reports/p8_oracle_execution_report.md`,
`reports/pbix_conversion_report.md`, `reports/pbix_verification.json`.

### 2.2 Testing and notebook

- `python -m unittest discover -s tests -v` → **35 tests, OK**;
  evidence `reports/p15_testing/python_test_results.txt` and
  `reports/p15_testing/P15_test_cases.csv`.
- Executed notebook `notebooks/exploratory_analysis.ipynb`: **9/9 code cells**,
  **6 embedded figures**, 0 errors; execution record
  `reports/notebook_validation.json`; supplied notebook PDF preserved at
  `notebooks/Inventory_Analysis_Notebook_Full.pdf`.

### 2.3 Oracle (disposable container only)

- Executed `sql/*.sql` on a **disposable Oracle Database 21c Express Edition**
  container (`gvenzl/oracle-xe:21-slim`), not on the user's database.
- SQL*Loader loaded all 8 parent/child tables with `rc=0`, 0 rejected; 17 views
  created; `sp_generate_stock_alerts` compiled and inserted **399** alert rows
  (`HEALTHY=238`, `WARNING_BELOW_ROP=161`, no critical/no-demand rows); no
  `ORA-`, `SP2-`, or `PLS-` errors.
- Cross-layer parity on the disposable container matched Python. **Official
  sign-off in the target Oracle database is still pending.**
- Evidence: `reports/p8_oracle_execution_report.md`; user-supplied Oracle
  screenshots in `docs/screenshots/oracle/` (12 images + README; image contents
  were not OCR-verified by the assistant).

### 2.4 Power BI artifacts

**Converted PBIX:** `powerbi/inventory_stockout_dashboard.pbix`
- Size **2,054,294 bytes**; SHA-256
  `a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da`.
- Created in **Power BI Desktop 2.161.851.0** from a temporary normalized copy
  of the user-supplied PBIP; the repo copy of the supplied PBIP remains
  verbatim.
- Reopened from disk in a fresh Desktop process and verified:
  - **6 tables** with row counts matching `data/cleaned/`:
    `cleaned_inventory` 399, `cleaned_products` 20,
    `cleaned_purchase_orders` 71, `cleaned_sales` 73,100,
    `cleaned_warehouses` 20, `dim_date` 731.
  - **12 supplied KPI measures**, all DAX results matching Python/cleaned CSVs
    (see KPI table above; complete table in `reports/pbix_conversion_report.md`).
  - **9 user-defined relationships** from the supplied PBIP plus **5 Power BI
    auto date/time relationships** (hidden local date tables) = 14 relationships
    in model metadata.
  - **1 blank report page** `Inventory Overview` (1280 × 720, FitToPage,
    **0 visuals**).
  - Embedded data snapshot opens standalone; refreshing on another machine
    requires re-pointing `pDataFolder` to the local
    `powerbi/Inventory_analysis_dashboard/Data` folder.

**Supplied PBIP:** `powerbi/Inventory_analysis_dashboard/`
- Extracted verbatim (22 files) from user-supplied
  `docs/originals/Inventory_analysis_dashboard_PBIP.zip` (SHA-256
  `bb94ace2557b3b8c06d2035034eb17f96bd6a80461b1e0563ed8b41657fd0b69`).
- As supplied it failed to open in Desktop 2.161.851.0 (`Missing required
  artifact 'model.bim'`); a temporary normalized working copy was used for
  conversion (normalization details in `reports/pbix_conversion_report.md`).
- The 6 CSVs in its `Data/` folder are SHA-256 identical to `data/cleaned/`.

**Other supplied Power BI artifacts (separate from the PBIX):**
- `powerbi/detailed_dashboard_export.pdf` — user-supplied **3-page** dashboard
  PDF (PDF producer: ReportLab); text-extracted KPI/PO totals match cleaned
  data. Not exported from the PBIX; SRS FR18 mentions a 4-page export — confirm
  with the instructor whether a 4th page is required.
- `powerbi/visuals/` — 11 supplied static PNGs (7 charts + 4 KPI cards); these
  are **not** PBIX screenshots.

### 2.5 Demo videos and public links

Two user-supplied MP4 videos are committed in `media/` (verbatim originals also
in `docs/originals/`). Both are **presentation/slide-style walkthroughs with no
audio — not screen recordings of Power BI Desktop/PBIX or of the live repository
UI**. Full details: `media/README.md`, `media/demo_video_link.txt`.

| Video | Duration / format | Size / SHA-256 | Google Drive link |
|---|---|---|---|
| `Inventory_Stockout_Analysis_Repo_Demo.mp4` | 00:01:09.97; 1280×720; 30 fps; H.264; no audio; 8 visible numbered slides (02–09) | 484,377 bytes; `00e78d3b36e1c89046db2202e1e433e1cd95f4234178a2d3edca6c77f974f9a3` | <https://drive.google.com/file/d/1NVIaAeAT8Wi9-WbGs2A3mdfQHyyPyMCQ/view?usp=sharing> |
| `Inventory_Analysis_Dashboard_Demo.mp4` | 00:00:42.00; 1280×720; 25 fps; H.264; no audio; 6 slides | 291,654 bytes; `fb80cbd7f9684f47a9e1acac58b12e11eee99bc5a695e8a51af97096d3e118ac` | <https://drive.google.com/file/d/1-JNbR2yrR_UFwVKGZTrXHmZdmy5MMOOx/view?usp=sharing> |

Both links were fetched on 2026-12-27 via Google Drive download; downloaded
sizes and SHA-256 hashes matched the local `media/` copies byte-for-byte.
Observed defect: on the repo demo's final summary slide (~56–63 s), the last
bullet overlaps another line and is unreadable as rendered.

### 2.6 Repository and documentation

- Git remote pushed; baseline `c25c395` on `main`; working tree clean.
- Supplied originals (SRS v1/v2, reviews, P7, data dictionary, P4B, metadata,
  notebook, PDF, visuals, PBIP, demo videos) preserved in `docs/originals/`.
- Reports/documentation include `README.md`, `docs/P12*`, `docs/P13*`,
  `docs/P15*`, `docs/P18_final_audit.md`, `reports/pbip_inspection.md`,
  `reports/pbix_conversion_report.md`, `reports/pbix_verification.json`,
  `media/README.md`, `media/demo_video_link.txt`.

---

## 3. Deliverable checklist (honest status)

| Deliverable | Status | Location / note |
|---|---|---|
| Raw + cleaned datasets, quarantine, logs | Present | `data/`; raw Kaggle kept local/gitignored |
| Synthetic data generator (seed 42) | Present | `src/01_generate_synthetic_data.py` |
| Python cleaning + KPI + chart pipeline | Present, executed, 35 tests PASS | `src/`, `tests/`, `reports/` |
| Executed notebook + notebook PDF | Present | `notebooks/` |
| Oracle SQL / PL-SQL scripts | Present, disposable-container verified; official sign-off pending | `sql/` |
| ER / star-schema diagram | Mermaid source present; **PNG missing** | `docs/er_star_schema.mmd` |
| Power BI PBIX | Converted; **report visuals/DAX incomplete** | `powerbi/inventory_stockout_dashboard.pbix` |
| Supplied Power BI dashboard PDF | Present (3 pages; separate supplied artifact) | `powerbi/detailed_dashboard_export.pdf` |
| Power BI visuals | 11 supplied static PNGs (not PBIX screenshots) | `powerbi/visuals/` |
| PBIX dashboard screenshots | **Missing** | PBIX page is blank |
| Published Power BI link | **Not supplied** (optional) | None exists; do not invent |
| Demo videos + public links | Present and verified | `media/`, `media/demo_video_link.txt` |
| Oracle screenshots | 12 supplied images + README | `docs/screenshots/oracle/` |
| Test cases and results | Present; Python PASS, other layers partial/pending | `docs/test_cases_and_results.md`, `reports/` |
| Data dictionary, insights summary, audit | Present | `docs/`; `docs/P18_final_audit.md` |

---

## 4. What is explicitly NOT claimed

- No full 4-page Power BI dashboard exists in the PBIX (only the supplied blank
  `Inventory Overview` page plus 12 base KPI measures).
- No ROP, safety-stock, stock-cover, or alert DAX measures exist in the PBIX.
- No PBIX dashboard screenshots exist, and no PDF was exported from the PBIX.
- No published Power BI Service link exists.
- The demo videos are slide-style walkthroughs; they are not screen recordings
  of Power BI Desktop, the PBIX, or the live repository UI.
- No official PASS is claimed for Oracle execution in the user's database.
- Kaggle licence/owner status is unknown and not invented; raw Kaggle is not
  redistributed.
- No business insights, numbers, URLs or test results were fabricated.

---

## 5. Remaining work (prioritized)

1. **Complete the Power BI report build** in `powerbi/inventory_stockout_dashboard.pbix`:
   - add the 4 pages/visuals/slicers per `docs/P12_powerbi_dashboard_design.md`
     (Inventory Overview, Sales Analysis, Stock-Out Analysis, Supplier Analysis);
   - add ROP/safety-stock/stock-cover/alert DAX measures per
     `docs/P12_powerbi_dax_measures.md`;
   - refresh, save, and verify DAX parity against Python/Oracle.
2. **Produce final Power BI deliverables:** actual PBIX screenshots and a
   real 4-page Power BI PDF export (confirm whether the supplied 3-page PDF
   needs a 4th page for SRS FR18).
3. **Optional publish:** publish to Power BI Service only if an account exists;
   record the real URL only after publishing.
4. **Run Oracle P8/P9/P10 in the target Oracle database** and record official
   PASS evidence (counts, negative constraint proofs, `MINUS`, parity, timing).
5. **Verify Kaggle dataset licence/owner** before redistributing raw data.
6. **Render `docs/er_star_schema.png`** from the Mermaid source.
7. **Confirm SRS-v2 alignment scope** with the instructor and reconcile any
   naming/schema differences documented in `docs/reconciliation_srs_v2.md`.

---

## 6. Evidence index

| Artifact | Path |
|---|---|
| Final audit / status summary | `docs/P18_final_audit.md` |
| PBIX conversion report | `reports/pbix_conversion_report.md` |
| PBIX raw verification record | `reports/pbix_verification.json` |
| PBIP inspection | `reports/pbip_inspection.md` |
| Oracle disposable execution evidence | `reports/p8_oracle_execution_report.md` |
| Python test results | `reports/p15_testing/python_test_results.txt` |
| Notebook validation | `reports/notebook_validation.json` |
| Python KPI summary | `reports/python_kpi_summary.json` |
| Demo video metadata + links | `media/README.md`, `media/demo_video_link.txt` |
| Originals preservation | `docs/originals/README.md` |

---

Prepared from actual repository artifacts and observed verification output on
2026-12-27. This is a project-status report, not a Power BI dashboard export.
Unverified, missing, or pending items are explicitly labelled as such.

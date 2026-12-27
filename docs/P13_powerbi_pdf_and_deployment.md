# P13 — Dashboard Documentation, PDF Export & Deployment

**PBIX converted from the supplied PBIP; the 4-page report/PDF export is still
incomplete.** On 2026-12-27 the user supplied an editable **Power BI Project
(PBIP)** archive (`powerbi/Inventory_analysis_dashboard/`) and the **Power BI
dashboard PDF** stored at `powerbi/detailed_dashboard_export.pdf`. On the same
date the supplied PBIP (normalized in a temporary working copy) was loaded and
refreshed in **Power BI Desktop 2.161.851.0** and saved as
**`powerbi/inventory_stockout_dashboard.pbix`** (2,054,294 bytes; SHA-256
`a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da`; evidence:
`reports/pbix_conversion_report.md`). The reopened PBIX has the 6 tables, 12
supplied KPI measures (DAX values match cleaned CSVs/Python), 9 user-defined
relationships (+5 Desktop auto date/time relationships) and **one blank report
page** (`Inventory Overview`, 0 visuals). It is a conversion of the PBIP, **not**
a completed 4-page SRS dashboard.

The dashboard PDF has **3 pages** (PDF producer metadata: ReportLab) and its
text-extracted KPI totals and PO table match the cleaned CSVs. It is the
project's submitted dashboard PDF deliverable, a separate user-supplied artifact
**not exported from the PBIX**. Note: SRS FR18 describes a 4-page export — confirm
with the instructor if an extra page is required. The 11 visual PNGs in
`powerbi/visuals/` (7 charts + 4 KPI cards) are supplied chart/KPI visuals, not
screenshots of a `.pbix`. **No actual PBIX dashboard screenshots and no published
link exist** — do not claim those. Two user-supplied **demo videos** are in
`media/` and hosted on Google Drive (repo demo 1:10, dashboard demo 0:42; links
in `media/demo_video_link.txt`, verified downloadable/byte-identical 2026-12-27;
slide-style presentation videos, no audio, not screen recordings of Power BI
Desktop/PBIX; `media/README.md`). Below are the honest status and remaining steps.

## Supplied artifacts and converted PBIX (2026-12-27)

- **`powerbi/inventory_stockout_dashboard.pbix`** — **PBIX converted from the
  supplied PBIP** in Power BI Desktop 2.161.851.0. Reopened cleanly from disk:
  - 6 tables: `cleaned_inventory` (399 rows), `cleaned_products` (20),
    `cleaned_purchase_orders` (71), `cleaned_sales` (73,100),
    `cleaned_warehouses` (20), `dim_date` (731) — row counts match
    `data/cleaned/`.
  - 12 supplied KPI measures; DAX results verified against cleaned CSVs/Python
    (Net Sales `494,971,374.9485` → displayed ₹494,971,374.95; Total Units Sold
    9,975,582; Total Sales Records 73,100; Purchase Orders Count 71; Ordered
    Quantity 7,802; Received Quantity 3,315; plus inventory/average measures).
  - 9 user-defined relationships from the PBIP + 5 Desktop auto date/time
    relationships (hidden `DateTableTemplate_*`/`LocalDateTable_*` tables) = 14
    relationships in model metadata.
  - **1 blank report page** (`Inventory Overview`, 1280×720, 0 visuals); no
    ROP/safety-stock/stock-cover/alert measures.
  - Imported data is embedded, so it opens standalone. The embedded `pDataFolder`
    points at this machine's repo `Data` folder; **Refresh on another machine
    requires re-pointing `pDataFolder`** to the local
    `powerbi\Inventory_analysis_dashboard\Data` folder.
- **`powerbi/Inventory_analysis_dashboard/`** — supplied editable **PBIP**,
  extracted verbatim (22 files) from `Inventory_analysis_dashboard_PBIP.zip`
  (original preserved in `docs/originals/`). Contains a `.pbip` entry point,
  6 CSVs in `Data/` **SHA-256 identical to `data/cleaned/`**, a TMDL semantic
  model with 6 tables, 9 relationships and 12 KPI measures, and one blank report
  page. Its `README.txt` states it is an editable PBIP, not a PBIX export.
  `pDataFolder` defaults to `C:\Inventory_analysis_dashboard\Data`. **As supplied
  it did not open in Power BI Desktop 2.161.851.0** (`Issues were found …
  Missing required artifact 'model.bim'`); the repo copy is left verbatim and a
  temporary normalized working copy was used for the conversion (edits listed in
  `reports/pbix_conversion_report.md`). See also `reports/pbip_inspection.md`.
- **`powerbi/detailed_dashboard_export.pdf`** — user-supplied Power BI dashboard
  PDF (original name `Inventory_Analysis_Dashboard_Updated.pdf`, preserved in
  `docs/originals/`). 3 pages; PDF producer ReportLab.
- **`powerbi/visuals/`** — 7 chart PNGs + 4 KPI-card PNGs (180 DPI metadata) from
  the user-supplied zip; see `powerbi/visuals/README.md`.
- **Still missing:** report visuals/pages and the full 4-page report (the PBIX has
  the supplied blank page only), ROP/safety-stock/alert DAX measures, actual
  PBIX dashboard screenshots, a Power BI-exported 4-page PDF, full
  Oracle-to-DAX parity for ROP/alert measures, and (optional) a real published
  link.

## Build + save
1. Open the converted PBIX `powerbi/inventory_stockout_dashboard.pbix` (imported
   data embedded; on another machine set `pDataFolder` to the local Data folder
   and Refresh), or open the supplied PBIP after normalizing it as noted in the
   conversion report. Confirm the 6 tables load.
2. Continue the report build: add the 4 pages (`docs/P12_powerbi_dashboard_design.md`)
   and DAX (`docs/P12_powerbi_dax_measures.md`), including the ROP/safety-stock/
   alert measures the supplied model does not have.
3. Save; keep the data snapshot and re-point + Refresh after re-exporting
   Oracle-view CSVs.

## Export PDF
File → Export → **Export to PDF** (or Publish → Power BI Service → Export → PDF).
Choose pages; export layout. The current
`powerbi/detailed_dashboard_export.pdf` is the user-supplied 3-page dashboard PDF,
not a PBIX export. Replace it with a real 4-page Power BI Desktop export only once
that report exists. Capture actual PBIX screenshots only after the report is built
(`docs/screenshots/` + README screenshots section are still pending).

## Publish + shareable link (if account supports)
1. `publish` → choose workspace. 2. Service → set up **scheduled refresh**.
3. Share / Manage permissions. 4. Copy link **only after published**.
**Power BI gateway:** because the source is an **exported CSV snapshot (Import
mode)**, **no on-premises data gateway is required.** A gateway **is** needed ONLY
if you switch to **live Oracle** connections (not the locked setup); a locally
hosted Oracle + published web report would need an on-premises data gateway or a
static snapshot. We use static snapshot/import. **No published URL exists yet —
do not claim one.**

## Report structure + explanations (to fill with ACTUAL results after building)
- Page 1 Inventory Overview; Page 2 Sales; Page 3 Stock-Out; Page 4 Supplier.
- KPI card meanings; each chart's data + reading; slicers; conditional
  formatting; alert labels; what NOT to infer (no invented insights);
  limitations; data snapshot date; provenance (synthetic vs Kaggle); formula notes.

## Page-by-page + KPI notes (template; populate from real output)
`docs/P12_powerbi_dashboard_design.md`. Insights + recommendations: derive only
from actual KPIs (`reports/python_kpi_summary.json`; Oracle view output) — e.g.
counts of WARNING_BELOW_ROP/CRITICAL_ZERO_STOCK, lead-time spread, stock-cover
distribution. **No fabricated numbers.**

## Final P13 checklist (honest)
[x] Dashboard PDF supplied (`powerbi/detailed_dashboard_export.pdf`; 3 pages;
user-supplied, separate from the PBIX) · [x] PBIP supplied
(`powerbi/Inventory_analysis_dashboard/`, verbatim; normalized temp copy used for
Desktop conversion, edits documented) · [x] PBIX saved
(`powerbi/inventory_stockout_dashboard.pbix`; converted from supplied PBIP;
6 tables, 12 supplied KPI measures, 1 blank page) · [x] Supplied 12 KPI DAX
measures verified vs cleaned CSV/Python (`reports/pbix_conversion_report.md`) ·
[ ] Full 4-page report/visuals + ROP/safety/alert DAX built in PBIX · [ ] Actual
PBIX dashboard screenshots · [ ] Full Oracle-to-Power BI parity (ROP/alert not
built yet) · [ ] publish (optional) · [ ] published Power BI link recorded (only
if real; none supplied) · [x] local demo videos + hosted Google Drive links
supplied and verified (`media/`; slide-style, not PBIX screen recordings;
`media/demo_video_link.txt`) · [x] gateway status documented (none for
Import CSV snapshot) · [x] no fabricated insights · [x] README/P13 updated with
honest status.

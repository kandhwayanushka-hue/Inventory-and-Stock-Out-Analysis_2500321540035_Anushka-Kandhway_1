# powerbi/

Power BI source is **locked**: cleaned CSV exports from Oracle views
(`sql/07_create_views.sql`), **Import mode**, snapshot/import workflow (not live
Oracle, no gateway, no claimed published link).

## Present in this folder

- **`inventory_stockout_dashboard.pbix`** — **PBIX converted from the supplied
  PBIP in Power BI Desktop 2.161.851.0** on 2026-12-27 (full evidence:
  `reports/pbix_conversion_report.md`, `reports/pbix_verification.json`).
  - Size **2,054,294 bytes**; SHA-256
    `a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da`.
  - Reopened from disk in a fresh Power BI Desktop process: **6 tables**
    (`cleaned_inventory` 399 rows, `cleaned_products` 20,
    `cleaned_purchase_orders` 71, `cleaned_sales` 73,100,
    `cleaned_warehouses` 20, `dim_date` 731), **12 supplied KPI measures**,
    **9 user-defined relationships** from the PBIP (+ 5 Desktop auto date/time
    relationships → 14 in model metadata), and **one blank report page**
    (`Inventory Overview`, 1280 × 720, 0 visuals).
  - DAX results of all 12 measures match the cleaned CSVs/Python (Net Sales
    ₹494,971,374.95, units 9,975,582, 73,100 records, 71 POs, ordered 7,802,
    received 3,315; full table in the conversion report).
  - Imported data is embedded, so the file opens standalone. The embedded
    `pDataFolder` points at this machine's
    `powerbi\Inventory_analysis_dashboard\Data`; on another machine re-point
    `pDataFolder` before **Refresh**.
  - **Report build is still incomplete:** no visuals, no ROP/safety-stock/
    stock-cover/alert measures, not the 4-page SRS FR18 dashboard. Supplied
    `README.txt` describing the PBIP remains under `Inventory_analysis_dashboard/`.
- **`Inventory_analysis_dashboard/`** — editable **Power BI Project (PBIP)**
  extracted verbatim (22 files) from the user-supplied
  `Inventory_analysis_dashboard_PBIP.zip` (original zip preserved at
  `docs/originals/`).
  - Contains 6 CSVs in `Data/` — **SHA-256 identical** to `data/cleaned/` —
    a TMDL semantic model with **6 tables, 9 relationships and 12 DAX measures**,
    and a report with **one blank page** (`Inventory Overview`, 1280×720).
  - Project `README.txt` states it is an editable PBIP, not a PBIX export.
  - Before refreshing, set the `pDataFolder` parameter to the full local path of
    `powerbi/Inventory_analysis_dashboard/Data` (or `data/cleaned`).
  - **As supplied it did not open in Power BI Desktop 2.161.851.0** (`Issues were
    found … Missing required artifact 'model.bim'`). The repo copy is left
    verbatim; a temporary normalized working copy (edits listed in
    `reports/pbix_conversion_report.md`) was used to produce the PBIX.
  - No visual containers, ROP/safety-stock/alert measures, or 4-page report yet.
  - Inspection evidence: `reports/pbip_inspection.md`.
- **`detailed_dashboard_export.pdf`** — **submitted Power BI dashboard PDF** supplied
  by the user (original name `Inventory_Analysis_Dashboard_Updated.pdf`, preserved
  unchanged in `docs/originals/`). **3 pages**; PDF producer metadata ReportLab;
  text-extracted KPI totals and PO table match the cleaned CSVs. Placed at the
  SRS-requested path as the project's dashboard PDF deliverable. It is a separate
  supplied artifact, **not exported from the converted PBIX**. Note: SRS FR18
  describes a 4-page export — confirm with the instructor if a 4th page is needed.
- **`visuals/`** — 11 PNGs extracted from the user-supplied
  `Inventory_Dashboard_Visuals_Full.zip` (original zip in `docs/originals/`):
  7 charts + 4 KPI cards, PNG DPI metadata 180. These are supplied chart/KPI visual
  exports (not screenshots of a `.pbix`). Details: `visuals/README.md`.

## Still missing (not faked)

- Full report build: 4 pages/visuals per `docs/P12`.
- Power BI ROP/safety-stock/stock-cover/alert DAX measures (the supplied
  PBIP/PBIX has only base sales/inventory/PO KPIs).
- Actual PBIX dashboard screenshots (the converted PBIX page is blank).
- Published link (optional; only if a real one exists).
- Official Oracle-view CSV export into `data/oracle_exports/` (currently Python-mirror
  previews copied from `data/powerbi_exports/` with an honest README) and full
  Oracle-to-Power BI parity sign-off for ROP/alert measures.
- Hosted demo video links: user-supplied Google Drive links are recorded in
  `media/demo_video_link.txt` and were verified (2026-12-27) to download
  byte-identically. Two local demo videos are in `media/` (`media/README.md`):
  a 1:10 repo walkthrough and a 0:42 dashboard walkthrough. Both are
  presentation/slide-style videos with no audio — not screen recordings of
  Power BI Desktop or the converted PBIX.

## Open/build steps

1. Open `powerbi/inventory_stockout_dashboard.pbix` (already contains the imported
   data) in Power BI Desktop. To refresh elsewhere: **Transform data → Manage
   Parameters** → set `pDataFolder` to the local full path of
   `...\powerbi\Inventory_analysis_dashboard\Data` (or `...\data\cleaned`), then
   **Refresh**.
2. Finish the report: add the 4 pages/visuals (`docs/P12_powerbi_dashboard_design.md`)
   and the ROP/safety-stock/alert measures (`docs/P12_powerbi_dax_measures.md`).
3. Save, export a real Power BI PDF/screenshots once the report is built; see
   `docs/P13_powerbi_pdf_and_deployment.md`.
4. The supplied PBIP can be used as an alternative source if normalized as noted
   in `reports/pbix_conversion_report.md`.

**STATUS: PBIX converted from supplied PBIP and data/DAX-verified in Power BI
Desktop 2.161.851.0 (1 blank page, 6 tables, 12 supplied KPI measures, 9 user
relationships + 5 auto date relationships); supplied PBIP + dashboard PDF
(3 pages) + 11 supplied visual PNGs present; two slide-style demo videos
present in `media/` with verified Google Drive links (`media/demo_video_link.txt`);
full report visuals/ROP/alert measures, actual PBIX screenshots and published
link not present (INCOMPLETE for the SRS 4-page dashboard, honest).**

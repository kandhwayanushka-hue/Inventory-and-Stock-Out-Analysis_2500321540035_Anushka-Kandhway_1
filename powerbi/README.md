# powerbi/

Power BI source is **locked**: cleaned CSV exports from Oracle views
(`sql/07_create_views.sql`), **Import mode**, snapshot/import workflow (not live
Oracle, no gateway, no claimed published link).

## Present in this folder (supplied by user, 2026-12-27)

- **`Inventory_analysis_dashboard/`** — editable **Power BI Project (PBIP)** extracted
  from the user-supplied `Inventory_analysis_dashboard_PBIP.zip` (original zip
  preserved at `docs/originals/`). Open
  `Inventory_analysis_dashboard/Inventory_analysis_dashboard.pbip` in Power BI Desktop.
  - Contains 6 CSVs in `Data/` — **SHA-256 identical** to `data/cleaned/` —
    a TMDL semantic model with **6 tables, 9 relationships and 12 DAX measures**,
    and a report with **one blank page** (`Inventory Overview`, 1280×720).
  - Project `README.txt` states it is an editable PBIP, not a PBIX export.
  - Before refreshing, set the `pDataFolder` parameter to the full local path of
    `powerbi/Inventory_analysis_dashboard/Data` (or `data/cleaned`).
  - **Not opened/verified in Power BI Desktop in this environment.** No visual
    containers, ROP/safety-stock/alert measures, or 4-page report yet.
  - Inspection evidence: `reports/pbip_inspection.md`.
- **`detailed_dashboard_export.pdf`** — **submitted Power BI dashboard PDF** supplied
  by the user (original name `Inventory_Analysis_Dashboard_Updated.pdf`, preserved
  unchanged in `docs/originals/`). **3 pages**; PDF producer metadata ReportLab;
  text-extracted KPI totals and PO table match the cleaned CSVs. Placed at the
  SRS-requested path as the project's dashboard PDF deliverable. Note: SRS FR18
  describes a 4-page export — confirm with the instructor if a 4th page is needed.
- **`visuals/`** — 11 PNGs extracted from the user-supplied
  `Inventory_Dashboard_Visuals_Full.zip` (original zip in `docs/originals/`):
  7 charts + 4 KPI cards, PNG DPI metadata 180. These are supplied chart/KPI visual
  exports (not screenshots of a `.pbix`). Details: `visuals/README.md`.

## Still missing (not faked)

- **`inventory_stockout_dashboard.pbix`** — not included. Open the supplied PBIP in
  Power BI Desktop, set `pDataFolder`, refresh, finish the report/measures, then
  **Save As** this `.pbix` (or export a PBIP/PBIX with the full report).
- Full report build: 4 pages/visuals per `docs/P12`, stock-out/ROP/safety-stock/
  alert measures (the supplied PBIP has only base sales/inventory/PO KPIs).
- Power BI Desktop refresh verification, PBIX screenshots, DAX parity evidence.
- Published link (optional; only if a real one exists).
- Official Oracle-view CSV export into `data/oracle_exports/` (currently Python-mirror
  previews copied from `data/powerbi_exports/` with an honest README).

## Open/build steps for the supplied PBIP

1. Open Power BI Desktop → **File → Open** →
   `powerbi\Inventory_analysis_dashboard\Inventory_analysis_dashboard.pbip`.
2. **Transform data → Manage Parameters** → set `pDataFolder` to the full path of
   `...\powerbi\Inventory_analysis_dashboard\Data` (or `...\data\cleaned`).
3. **Refresh** and confirm the 6 tables load.
4. Add report visuals/pages and any ROP/alert measures (`docs/P12`), then
   **File → Save As** → `powerbi/inventory_stockout_dashboard.pbix`.
5. Export the Power BI PDF/screenshots once built; see
   `docs/P13_powerbi_pdf_and_deployment.md`.

**STATUS: editable PBIP project + submitted Power BI dashboard PDF (3 pages) +
11 supplied visual PNGs present; `.pbix` not generated, PBIP not Desktop-verified,
PBIX screenshots/DAX parity/published link not present (INCOMPLETE for `.pbix`/
Desktop verification, honest).**

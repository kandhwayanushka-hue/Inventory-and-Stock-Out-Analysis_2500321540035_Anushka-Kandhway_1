# powerbi/

Power BI source is **locked**: cleaned CSV exports from Oracle views
(`sql/07_create_views.sql`), **Import mode**, snapshot/import workflow (not live
Oracle, no gateway, no claimed published link).

## Present in this folder (supplied by user, 2026-12-27)

- **`detailed_dashboard_export.pdf`** — user-supplied static dashboard PDF
  (original name `Inventory_Analysis_Dashboard_Updated.pdf`, preserved unchanged in
  `docs/originals/`). **3 pages**, ReportLab metadata; text-extracted KPIs and PO
  table match the cleaned CSVs. **NOT a Power BI Desktop export**, not the 4-page
  Power BI PDF required by SRS FR18. Placed under the SRS-requested filename for
  the supplied artifact; treat it as a **static dashboard PDF partial deliverable**.
- **`visuals/`** — 11 PNGs extracted from the user-supplied
  `Inventory_Dashboard_Visuals_Full.zip` (original zip in `docs/originals/`):
  7 charts + 4 KPI cards, PNG DPI metadata 180. These are **static chart/KPI visual
  exports, not Power BI Desktop screenshots**. Details: `visuals/README.md`.

## Still missing (not faked)

- **`inventory_stockout_dashboard.pbix`** — not built. Requires Power BI Desktop
  (not available in this environment) and verification of the DAX measures.
- A true **4-page Power BI Desktop PDF export** (`powerbi/detailed_dashboard_export.pdf`
  as specified by FR18). The supplied 3-page static PDF above does not satisfy this.
- Published link (optional; only if a real one exists), Power BI screenshots, and
  Power BI DAX parity evidence.
- Official Oracle-view CSV export into `data/oracle_exports/` (currently Python-mirror
  previews copied from `data/powerbi_exports/` with an honest README).

## Build instructions

- Build in Power BI Desktop; see `docs/P12_powerbi_dashboard_design.md`,
  `docs/P12_powerbi_dax_measures.md`, `docs/P13_powerbi_pdf_and_deployment.md`.
- Save `powerbi/inventory_stockout_dashboard.pbix` once actually built.
- Export the real Power BI PDF to `powerbi/detailed_dashboard_export.pdf` (replacing
  the supplied static PDF only after the real export exists).

**STATUS: PBIX NOT built; supplied static 3-page PDF + 11 static visuals present;
no Power BI Desktop export, no published link (INCOMPLETE, honest).**

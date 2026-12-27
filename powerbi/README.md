# powerbi/

Power BI source is **locked**: cleaned CSV exports from Oracle views
(`sql/07_create_views.sql`), **Import mode**, snapshot/import workflow (not live
Oracle, no gateway, no claimed published link).

## Present in this folder (supplied by user, 2026-12-27)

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

- **`inventory_stockout_dashboard.pbix`** — not included. Requires Power BI Desktop
  and verification of the DAX measures/refresh.
- Actual `.pbix` dashboard screenshots and Power BI DAX parity evidence.
- Published link (optional; only if a real one exists).
- Official Oracle-view CSV export into `data/oracle_exports/` (currently Python-mirror
  previews copied from `data/powerbi_exports/` with an honest README).

## Build instructions

- Build in Power BI Desktop; see `docs/P12_powerbi_dashboard_design.md`,
  `docs/P12_powerbi_dax_measures.md`, `docs/P13_powerbi_pdf_and_deployment.md`.
- Save `powerbi/inventory_stockout_dashboard.pbix` once actually built.
- Export/refresh the Power BI PDF to `powerbi/detailed_dashboard_export.pdf`; the
  user-supplied dashboard PDF is already present.

**STATUS: supplied Power BI dashboard PDF (3 pages) + 11 supplied visual PNGs
present; `.pbix`, PBIX screenshots, DAX parity and published link not present
(INCOMPLETE for `.pbix`/verification, honest).**

# P13 — Dashboard Documentation, PDF Export & Deployment

**PBIP + dashboard PDF supplied; PBIX still missing.** On 2026-12-27 the user
supplied an editable **Power BI Project (PBIP)** archive (`powerbi/Inventory_analysis_dashboard/`;
6 tables, 9 relationships, 12 KPI measures, one blank report page; not opened in
Power BI Desktop here) and the **Power BI dashboard PDF**, now stored at
`powerbi/detailed_dashboard_export.pdf` under the SRS-requested filename. It has
**3 pages** (PDF producer metadata: ReportLab) and its text-extracted KPI totals
and PO table match the cleaned CSVs. It is recorded as the project's submitted
dashboard PDF deliverable. Note: SRS FR18 describes a 4-page export — confirm with
the instructor if an extra page is required.

The user also supplied 11 visual PNGs in `powerbi/visuals/` (7 charts + 4 KPI
cards), which are supplied chart/KPI visuals, not screenshots of a `.pbix`. No
Power BI Desktop `.pbix`, PBIX screenshots, DAX parity evidence, or published link
exists — do **not** claim those. Below are steps + honest status.

## Supplied artifacts (2026-12-27)

- **`powerbi/Inventory_analysis_dashboard/`** — editable **Power BI Project (PBIP)**
  extracted from the user-supplied `Inventory_analysis_dashboard_PBIP.zip` (original
  zip preserved in `docs/originals/`). Contains a `.pbip` entry point, 6 CSVs in
  `Data/` that are **SHA-256 identical to `data/cleaned/`**, a TMDL semantic model
  with **6 tables, 9 relationships and 12 KPI measures**, and a report with **one
  blank page** (`Inventory Overview`, 1280×720) — no visual containers and no
  ROP/safety-stock/alert measures. Its `README.txt` explicitly calls it an editable
  PBIP, not a PBIX export. **Inspected as text/JSON here; not opened or refreshed in
  Power BI Desktop.** Before refresh, set parameter `pDataFolder` in
  `SemanticModel/definition/model.tmdl` (currently `C:\Inventory_analysis_dashboard\Data`)
  to the full local path of the included `Data` folder (or `data/cleaned`). See
  `reports/pbip_inspection.md` and `powerbi/README.md`.
- **`powerbi/detailed_dashboard_export.pdf`** — user-supplied Power BI dashboard
  PDF (original name `Inventory_Analysis_Dashboard_Updated.pdf` preserved in
  `docs/originals/`). 3 pages; PDF producer ReportLab. Text-extracted KPI totals
  match the cleaned CSVs (Net Sales ₹494.97M / exact ₹494,971,374.95; units
  9,975,582; 73,100 sales records; 71 POs; ordered 7,802; received 3,315) and the
  PO-status table matches `cleaned_purchase_orders.csv`.
- **`powerbi/visuals/`** — 7 chart PNGs + 4 KPI-card PNGs (180 DPI metadata) from
  the user-supplied zip; see `powerbi/visuals/README.md`.
- **Still missing:** `powerbi/inventory_stockout_dashboard.pbix`, a full multi-page
  report built in Power BI Desktop (the supplied PBIP has one blank page), screenshots
  of a built PBIX, Power BI DAX parity evidence, and (optional) a real published link.

## Build + save
1. Open the supplied PBIP in Power BI Desktop:
   `powerbi/Inventory_analysis_dashboard/Inventory_analysis_dashboard.pbip`; set
   `pDataFolder` to the full local path of `...\powerbi\Inventory_analysis_dashboard\Data`
   (or `...\data\cleaned`); **Refresh** and confirm the 6 tables load. Then build the
   4 pages (`docs/P12_powerbi_dashboard_design.md`) + DAX (`docs/P12_powerbi_dax_measures.md`),
   adding the ROP/safety-stock/alert measures the supplied model does not yet have.
2. **Save As `.pbix`** -> `powerbi/inventory_stockout_dashboard.pbix` (not committed
   until actually saved; honest). Keep data snapshot; re-point + Refresh after
   re-exporting Oracle-view CSVs.

## Export PDF
File -> Export -> **Export to PDF** (or Publish -> Power BI Service -> Export ->
PDF). Choose pages; export layout. The supplied dashboard PDF is already at
`powerbi/detailed_dashboard_export.pdf` (3 pages); replace it with a 4-page Power
BI Desktop export only if required/available. Capture actual PBIX screenshots ->
`docs/screenshots/` + README screenshots section.

## Publish + shareable link (if account supports)
1. `publish` -> choose workspace. 2. Service -> set up **scheduled refresh**.
3. Share / Manage permissions. 4. Copy link **only after published**.
**Power BI gateway:** because source = **exported CSV snapshot (Import mode)**,
**no on-premises data gateway is required.** A gateway **is** needed ONLY if you
switch to **live Oracle** connections (not our locked setup); a locally hosted
Oracle + published web report would need an on-premises data gateway or a static
snapshot. We use static snapshot/import. Don't claim a published URL.

## Report structure + explanations (fill with ACTUAL results after building)
- Page 1 Inventory Overview; Page 2 Sales; Page 3 Stock-Out; Page 4 Supplier.
- KPI card meanings; each chart's data + reading; slicers; conditional
  formatting; alert labels; what NOT to infer (no invented insights); limitations;
  data snapshot date; provenance (synthetic vs Kaggle); formula notes.

## Page-by-page + KPI notes (template; populate from real output)
`docs/P12_powerbi_dashboard_design.md`. Insights + recommendations: derive only
from actual KPIs (`reports/python_kpi_summary.json`; Oracle view output) — e.g.
counts of WARNING_BELOW_ROP/CRITICAL_ZERO_STOCK, lead-time spread, stock-cover
distribution. **No fabricated numbers.**

## Final P13 checklist (honest)
[x] Dashboard PDF supplied (`powerbi/detailed_dashboard_export.pdf`; 3 pages;
user-supplied Power BI dashboard PDF) · [x] PBIP supplied (`powerbi/Inventory_analysis_dashboard/`;
editable project, 1 blank page; not Desktop-verified) · [ ] PBIX saved · [ ] PBIX screenshots ·
[ ] DAX parity verified · [ ] publish (optional) · [ ] link recorded (only if
real) · [x] gateway status documented (none for Import CSV snapshot) · [x] no
fabricated insights · [x] README/P13 updated with honest status.

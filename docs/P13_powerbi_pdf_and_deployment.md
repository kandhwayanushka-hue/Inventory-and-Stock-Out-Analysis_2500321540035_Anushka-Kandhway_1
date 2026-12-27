# P13 — Dashboard Documentation, PDF Export & Deployment

**Partially supplied; PBIX still missing.** No Power BI Desktop/account here; no
real `.pbix` or published link exists. On 2026-12-27 the user supplied a **3-page
static dashboard PDF** (ReportLab metadata), now stored at
`powerbi/detailed_dashboard_export.pdf` under the SRS-requested filename. It is
**not a Power BI Desktop export** and does not satisfy the 4-page Power BI PDF
requirement. The user also supplied 11 static visual PNGs in `powerbi/visuals/`
(7 charts + 4 KPI cards), **not** Power BI screenshots. Do **not** claim a PBIX,
a Power BI Desktop PDF export, or a published link. Below are the exact steps +
honest status.

## Supplied artifacts (2026-12-27)

- **`powerbi/detailed_dashboard_export.pdf`** — user-supplied static dashboard PDF
  (original name `Inventory_Analysis_Dashboard_Updated.pdf` preserved in
  `docs/originals/`). 3 pages. Text-extracted KPI totals match the cleaned CSVs
  (Net Sales ₹494.97M / exact ₹494,971,374.95; units 9,975,582; 73,100 sales
  records; 71 POs; ordered 7,802; received 3,315) and the PO-status table matches
  `cleaned_purchase_orders.csv`. It is a **static PDF partial deliverable**, not
  Power BI output.
- **`powerbi/visuals/`** — 7 chart PNGs + 4 KPI-card PNGs (180 DPI metadata) from
  the user-supplied zip; see `powerbi/visuals/README.md`.
- **Still missing:** `powerbi/inventory_stockout_dashboard.pbix`, a real 4-page
  Power BI Desktop PDF export, screenshots of a built PBIX, DAX parity evidence,
  and (optional) a real published link.

## Build + save
1. Power BI Desktop -> build 4 pages (`docs/P12_powerbi_dashboard_design.md`)
   + DAX (`docs/P12_powerbi_dax_measures.md`) on CSVs-from-Oracle-views (Import).
2. **Save `.pbix`** -> `powerbi/inventory_stockout_dashboard.pbix` (not committed
   until actually saved; honest). Keep data snapshot; re-point + Refresh after
   re-exporting Oracle-view CSVs.

## Export PDF
File -> Export -> **Export to PDF** (or Publish -> Power BI Service -> Export ->
PDF). Choose all 4 pages; export layout. Save over
`powerbi/detailed_dashboard_export.pdf` only once the real Power BI export exists.
**Only claim the PDF as a Power BI export after it exists.** Capture real
screenshots -> `docs/screenshots/` + README screenshots section.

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
[ ] PBIX saved · [~] PDF supplied (static 3-page, **not** a Power BI Desktop
export; real 4-page export pending) · [~] visuals supplied (static PNGs; **not**
PBIX screenshots) · [ ] publish (optional) · [ ] link recorded (only if real) ·
[x] gateway status documented (none for Import CSV snapshot) · [x] no fabricated
insights · [x] README/P13 updated with honest status.

# P13 — Dashboard Documentation, PDF Export & Deployment

**NOT executed in this environment.** No Power BI Desktop/account here; no real
PBIX/PDF/published link exists. Do **not** claim one. Below are exact steps +
honest status. Business insights must come from **actual** dashboard data (see
`reports/python_kpi_summary.json` for Python-computed reference KPIs, not
fabricated narrative).

## Build + save
1. Power BI Desktop -> build 4 pages (`docs/P12_powerbi_dashboard_design.md`)
   + DAX (`docs/P12_powerbi_dax_measures.md`) on CSVs-from-Oracle-views (Import).
2. **Save `.pbix`** -> `powerbi/inventory_stockout_analysis.pbix` (not committed
   until actually saved; honest). Keep data snapshot; re-point + Refresh after
   re-exporting Oracle-view CSVs.

## Export PDF
File -> Export -> **Export to PDF** (or Publish -> Power BI Service -> Export ->
PDF). Choose pages; export layout. Save `powerbi/inventory_stockout_analysis.pdf`
(or `reports/`). **Only claim PDF after it exists.** Capture screenshots ->
`docs/` placeholders + README screenshots section.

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
[ ] PBIX saved · [ ] PDF exported · [ ] screenshots · [ ] publish (optional) ·
[ ] link recorded (only if real) · [ ] gateway status documented · [ ] no
fabricated insights · [ ] README updated.

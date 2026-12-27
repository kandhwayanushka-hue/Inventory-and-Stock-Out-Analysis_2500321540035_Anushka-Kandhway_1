# P12 — Power BI Dashboard Design

**Source (locked):** cleaned CSV exports generated from Oracle views
(`sql/07_create_views.sql`), **Import mode**, snapshot/import workflow.
**NOT live Oracle; no gateway; not a claimed published link.** The supplied PBIP
has now been converted to `powerbi/inventory_stockout_dashboard.pbix` in Power BI
Desktop 2.161.851.0 (`reports/pbix_conversion_report.md`), but the 4-page report
design below is still a build spec + exact column names and is **NOT built**.
Mirror previews exist in `data/powerbi_exports/` (Python-generated; official
source is Oracle-view CSVs).

> **Converted PBIX + supplied PBIP (2026-12-27):**
> `powerbi/inventory_stockout_dashboard.pbix` is the PBIX converted from the
> supplied PBIP via Power BI Desktop 2.161.851.0: 6 tables, 12 supplied KPI
> measures, 9 user-defined relationships (+5 Desktop auto date/time relationships),
> **1 blank report page** (`Inventory Overview`), 0 visuals, no ROP/safety-stock/
> alert measures. The supplied PBIP (`powerbi/Inventory_analysis_dashboard/`) is
> kept verbatim; as supplied it did not open in Desktop 2.161.851.0 (`model.bim`
> error), so a temporary normalized copy was used (`reports/pbip_inspection.md`,
> `reports/pbix_conversion_report.md`). The 4-page design below is still to be built.

## Data sources (CSV / Oracle-view exports)
`v_dim_date`, `v_products`, `v_warehouses`, `v_suppliers`, `v_inventory`,
`v_sales`, `v_purchase_orders`, `v_inventory_reorder`, `v_stock_alerts`,
`v_monthly_sales`, `v_product_sales`, `v_category_sales`, `v_supplier_lead_times`,
`v_product_summary`, `v_stock_alerts_table`. (`v_purchase_orders` `po_number`...)

## Relationships (star; single direction; **not** "auto" snowflake loops)
- `v_dim_date[full_date] 1—* v_sales[sale_date]` (also via `date_id`).
- `v_products[product_id] 1—* v_sales[product_id]`.
- `v_warehouses[warehouse_id] 1—* v_sales[warehouse_id]`.
- `v_products[product_id] 1—* v_inventory_reorder[product_id]`.
- `v_warehouses[warehouse_id] 1—* v_inventory_reorder[warehouse_id]`.
- `v_suppliers[supplier_id] 1—* v_inventory_reorder[supplier_id]`.
- `v_products/warehouses/suppliers 1—* v_purchase_orders`.
- `v_products/warehouses/suppliers 1—* v_stock_alerts`.
- Keep `v_inventory_reorder` measures independent; don't join duplicate-key views.

## PAGE 1 — INVENTORY OVERVIEW
KPIs: Total Products; Total Stock Quantity; Total Sales; Products Requiring
Replenishment; Critical Zero-Stock; **Inventory Health** (% HEALTHY). Visuals:
KPI cards; `alert_type` donut; stock cover histogram; top understocked table;
slicers `product_id`, `warehouse_id`, `category`, `supplier_id`, `year/month`,
`alert_type`. Conditional formatting: CRITICAL_ZERO_STOCK red,
WARNING_BELOW_ROP amber, NO_DEMAND grey, HEALTHY green.

## PAGE 2 — SALES ANALYSIS
Monthly sales trend line; product-wise sales bar; **category-wise** sales;
highest/lowest demand; KPI Total Units Sold, Avg Monthly, Zero-Sales %; slicers
category/product/warehouse/region/date/weather/seasonality.

## PAGE 3 — STOCK-OUT ANALYSIS
Zero-stock (CRITICAL_ZERO_STOCK); below ROP (WARNING_BELOW_ROP); NO_DEMAND
(informational); replenishment priority (`needs_replenishment`, reorder_point -
current_stock); `sigma_status=INSUFFICIENT_DATA`; stock cover; table with ADD,
sigma, SS, ROP, stock, gap; slicers. Locked labels + colors.

## PAGE 4 — SUPPLIER ANALYSIS
Supplier lead times (bar, avg/min/max/sample-σ); lead-time variation; PO status
bar; ordered vs received; supplier-wise performance **where supported by data**
(don't invent); slicers supplier/PO status/date.

## Conditional formatting + slicers + naming
4-label color map; KPI formats (2-dp display; underlying unrounded); slicers as
above; consistent `lower_snake_case`; no invented fields.

## DAX measures
See `docs/P12_powerbi_dax_measures.md` — **same formulas as Oracle/Python**
(`SS=1.65*STDEV.S*sqrt(LT)`, `ROP=ADD*LT+SS`, locked precedence, no rounding
until display). Don't re-implement conflicting variants.

## Build steps (Power BI Desktop)
Get Data -> Text/CSV (or Oracle DB if user chooses; locked default CSV-from-
Oracle-views) -> point to exported CSVs -> set types -> create relationships ->
New Measures (DAX) -> build pages/visuals/slicers/formatting -> Save `.pbix`
-> (P13) export PDF + publish if account supports + note gateway for live
Oracle. **A converted PBIX exists but its report page is blank; do not claim the
4-page dashboard, ROP/alert DAX or a published link until actually built.**

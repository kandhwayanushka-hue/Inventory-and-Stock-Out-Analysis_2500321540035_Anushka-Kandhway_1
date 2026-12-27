# powerbi/visuals/ — user-supplied static visual PNGs

Extracted verbatim from `Inventory_Dashboard_Visuals_Full.zip` (user-supplied;
zip preserved unchanged at `docs/originals/Inventory_Dashboard_Visuals_Full.zip`,
SHA-256 `1df99a9545692f35095b5f3d10384b872324b3c7fd1273b68e088915fed5ab9c`).
All 11 files are RGBA PNGs with 180 DPI metadata (verified with Pillow). Roles
below are from the supplied filenames; image internals were not OCR-verified.
They are **static chart/KPI visual exports**, **not** screenshots of a Power BI
Desktop `.pbix` report.

| File | Pixels | Type |
|---|---|---|
| `monthly_sales_trend.png` | 1433 × 568 | chart (monthly net sales) |
| `revenue_by_category.png` | 1073 × 568 | chart (net sales by category) |
| `sales_by_warehouse.png` | 1072 × 604 | chart (net sales by warehouse) |
| `current_stock_by_warehouse.png` | 1072 × 604 | chart (current stock by warehouse) |
| `top_products_by_sales.png` | 1072 × 623 | chart (top 10 products by net sales) |
| `purchase_orders_by_status.png` | 1073 × 566 | chart (PO counts/status) |
| `purchase_order_quantities.png` | 1073 × 566 | chart (ordered vs received qty) |
| `kpi_card_1.png` | 578 × 245 | KPI card |
| `kpi_card_2.png` | 578 × 245 | KPI card |
| `kpi_card_3.png` | 578 × 245 | KPI card |
| `kpi_card_4.png` | 578 × 245 | KPI card |

The supplied PDF (`powerbi/detailed_dashboard_export.pdf`) states its KPIs and
charts were calculated from the cleaned datasets. The notebook's executed text
output and the PDF KPI totals were cross-checked and match the cleaned CSVs
(`reports/notebook_validation.md`).

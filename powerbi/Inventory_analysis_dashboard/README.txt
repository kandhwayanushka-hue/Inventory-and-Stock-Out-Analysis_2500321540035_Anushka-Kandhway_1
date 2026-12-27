# Inventory Analysis Power BI Project

This is an editable Power BI Project (PBIP), not a PBIX export. Open `Inventory_analysis_dashboard.pbip` in Power BI Desktop.

## Included
- Six CSV files in `Data/`
- Semantic model authored in TMDL
- Relationships across sales, inventory, warehouse, product, purchase-order and date tables
- DAX KPI measures: Net Sales Value, Total Units Sold, Total Sales Records, Average Selling Price, Total Ordered Units, Average Discount
- Blank report page named Inventory Overview, ready for visuals

## First-time setup
1. Extract the complete folder to a short path, e.g. `C:\Inventory_analysis_dashboard`.
2. Open `Inventory_analysis_dashboard.pbip` in Power BI Desktop.
3. In Power Query / Manage Parameters, edit `pDataFolder` to the full path of the extracted `Data` folder, e.g. `C:\Inventory_analysis_dashboard\Data`.
4. Refresh the model.

## Suggested report visuals
- KPI cards: Net Sales Value, Total Units Sold, Total Sales Records, Average Selling Price
- Line chart: `dim_date[month_start_date]` by `cleaned_sales[Net Sales Value]`
- Bar chart: `cleaned_sales[category]` by `cleaned_sales[Net Sales Value]`
- Bar chart: `cleaned_warehouses[warehouse_name]` by `cleaned_sales[Total Units Sold]`
- Inventory bar chart: `cleaned_warehouses[warehouse_name]` by `cleaned_inventory[current_stock]`
- Purchase-order status chart: `cleaned_purchase_orders[po_status]` by count of `po_id`

## Data notes
- `cleaned_products.csv` contains product IDs and source flags only; it does not contain product names.
- Purchase-order, inventory and warehouse rows include synthetic-data flags. Review those flags before presenting operational conclusions.
- Sales dates run from 2022-01-01 through 2024-01-01; January 2024 is only a partial month in this dataset.
- `cleaned_inventory[safety_stock]` includes a missing value; it is not converted to zero.

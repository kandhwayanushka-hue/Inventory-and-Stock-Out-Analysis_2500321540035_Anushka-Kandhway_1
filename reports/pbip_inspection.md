# PBIP inspection — `powerbi/Inventory_analysis_dashboard/`

**Supplied file:** `Inventory_analysis_dashboard_PBIP.zip` (1,899,571 bytes; SHA-256
`bb94ace2557b3b8c06d2035034eb17f96bd6a80461b1e0563ed8b41657fd0b69`).
Original zip preserved verbatim at `docs/originals/Inventory_analysis_dashboard_PBIP.zip`;
extracted project at `powerbi/Inventory_analysis_dashboard/` (22 files, 8,419,453 bytes
uncompressed; all 22 entry hashes match the zip).

## What it contains
- `Inventory_analysis_dashboard.pbip` — Power BI Project entry point (version 1.0).
- `Inventory_analysis_dashboard.Report/` — report definition with **one page**,
  `Inventory Overview` (1280 × 720), **blank** (no visual containers/visual JSON).
- `Inventory_analysis_dashboard.SemanticModel/` — TMDL model:
  - **6 tables:** `cleaned_inventory`, `cleaned_products`, `cleaned_purchase_orders`,
    `cleaned_sales`, `cleaned_warehouses`, `dim_date`.
  - **9 single-direction relationships** linking sales/inventory/purchase orders to
    warehouses/products and dates (`order_date`, `snapshot_date`, `sale_date` → `dim_date.full_date`).
  - **12 DAX measures** (no ROP/safety-stock/alert measures):
    - `cleaned_sales`: `Net Sales Value` = `SUMX(cleaned_sales, units_sold * price * (1 - DIVIDE(discount, 100)))`,
      `Total Units Sold`, `Total Sales Records`, `Average Selling Price`,
      `Total Ordered Units`, `Average Discount`
    - `cleaned_inventory`: `Current Stock`, `Stock On Order`, `Inventory Records`
    - `cleaned_purchase_orders`: `Purchase Orders Count`, `Ordered Quantity`, `Received Quantity`
  - Import-mode Power Query partitions read `pDataFolder & "/<csv>"`.
- `Data/` — 6 CSVs. **All six SHA-256 hashes are byte-identical to the repo's
  `data/cleaned/` files** (`cleaned_sales.csv`, `cleaned_inventory.csv`,
  `cleaned_products.csv`, `cleaned_warehouses.csv`, `dim_date.csv`,
  `cleaned_purchase_orders.csv`).
- `README.txt` — project instructions; explicitly says: *"This is an editable Power
  BI Project (PBIP), not a PBIX export. Open `Inventory_analysis_dashboard.pbip` in
  Power BI Desktop."*

## Required edit before opening/refreshing
`SemanticModel/definition/model.tmdl` currently defines:
`pDataFolder = "C:\Inventory_analysis_dashboard\Data"`.
After extracting to the repo, in Power BI Desktop → **Transform data / Manage
Parameters**, set `pDataFolder` to the full local path of the included `Data` folder
(for example `C:\Users\ADMIN\OneDrive\Desktop\Inventory_Stock_Out_Analysis\powerbi\Inventory_analysis_dashboard\Data`)
or to `...\data\cleaned`, then **Refresh**.

## Honest status / limits
- Valid PBIP structure and JSON/TMDL read as text; **not opened/executed in Power BI
  Desktop in this environment**, so refresh/render is **not claimed as PASS**.
- **Not a `.pbix`** and not a 4-page report. It is an editable Power BI Project starter:
  one blank page + semantic model. The supplied dashboard PDF (`powerbi/detailed_dashboard_export.pdf`)
  and visual PNGs (`powerbi/visuals/`) remain separate supplied artifacts.
- Still needed inside Power BI Desktop: report visuals/layout (4 pages per SRS),
  ROP/safety-stock/alert KPIs and any needed tables/measures, refresh verification,
  Save As `powerbi/inventory_stockout_dashboard.pbix`, PBIX screenshots and DAX parity.
- The model's `Net Sales Value` DAX formula is mathematically the same calculation as
  the notebook's `units_sold * price * (1 - discount / 100)` (discount is 0–20 percent);
  notebook/SQL output is ₹494,971,374.95. DAX was not executed in Power BI here.

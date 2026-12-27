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

## Parameter + conversion outcome
`SemanticModel/definition/model.tmdl` currently defines:
`pDataFolder = "C:\Inventory_analysis_dashboard\Data"`.
After extracting to the repo, set `pDataFolder` to the full local path of the
included `Data` folder (for example
`C:\Users\ADMIN\OneDrive\Desktop\Inventory_Stock_Out_Analysis\powerbi\Inventory_analysis_dashboard\Data`)
or to `...\data\cleaned`, then **Refresh**.

**Conversion (2026-12-27):** the repo PBIP files are still verbatim. Opening the
supplied PBIP as-is in Power BI Desktop 2.161.851.0 failed with `Issues were
found` / `Missing required artifact 'model.bim'`. A temporary working copy was
normalized (TMDL tabs, `tables/` subfolder, `database.tmdl`, `definition.pbism`
version 4.0, BOM removed, `report.json` baseTheme adjustment, `pDataFolder` set),
loaded/refreshed in Power BI Desktop 2.161.851.0, and saved as
`powerbi/inventory_stockout_dashboard.pbix`. Full details, hashes and verification:
`reports/pbix_conversion_report.md`; raw record `reports/pbix_verification.json`.

## Honest status / limits
- **Text/JSON inspection** of the repo PBIP is valid; the supplied PBIP itself was
  **not loadable as-is** in Power BI Desktop 2.161.851.0 here. The normalized
  temporary copy did load, refreshed all 6 tables, and its saved PBIX reopened.
- **PBIX generated** (`powerbi/inventory_stockout_dashboard.pbix`, 2,054,294 bytes,
  SHA-256 `a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da`):
  same 6 tables, 12 supplied KPI measures (DAX values match cleaned CSVs; Net Sales
  `494,971,374.9485`), 9 user-defined relationships (+5 Desktop auto date/time
  relationships) and **one blank page** (`Inventory Overview`, 0 visuals).
- **Still incomplete for SRS FR18/AC08:** no report visuals/pages, no
  ROP/safety-stock/stock-cover/alert measures, no PBIX screenshots, no published
  link. The supplied dashboard PDF (`powerbi/detailed_dashboard_export.pdf`) and
  visual PNGs (`powerbi/visuals/`) remain separate supplied artifacts.

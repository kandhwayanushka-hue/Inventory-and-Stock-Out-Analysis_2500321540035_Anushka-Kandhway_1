# PBIP → PBIX conversion report — 2026-12-27

**Result:** `powerbi/inventory_stockout_dashboard.pbix` was produced in
**Power BI Desktop 2.161.851.0** (Microsoft Store build, installed on this
machine 2026-12-27) from the user-supplied Power BI Project
(`powerbi/Inventory_analysis_dashboard/`, extracted verbatim from
`docs/originals/Inventory_analysis_dashboard_PBIP.zip`). The PBIX opens in Power
BI Desktop with the imported data embedded, and its 12 supplied KPI measures
were verified against the cleaned CSVs. It is a **conversion of the supplied
PBIP**, not a new 4-page dashboard build: the report still has **one blank page**
(no visuals, no ROP/safety-stock/alert measures).

## Input (unchanged)

- Supplied zip: `docs/originals/Inventory_analysis_dashboard_PBIP.zip`
  - Size 1,899,571 bytes; SHA-256
    `bb94ace2557b3b8c06d2035034eb17f96bd6a80461b1e0563ed8b41657fd0b69`
  - 22 extracted files in `powerbi/Inventory_analysis_dashboard/`
  - 6 tables, 12 KPI measures, 9 user-defined relationships, 1 blank report page
    (`Inventory Overview`); 6 CSVs in `Data/` SHA-256-identical to `data/cleaned/`
  - Structure inspection: `reports/pbip_inspection.md`
- `powerbi/Inventory_analysis_dashboard/` was **left verbatim** (unchanged).

## Why the supplied PBIP needed a working copy

Opening the supplied PBIP directly in Power BI Desktop 2.161.851.0 showed
`Issues were found` and:

```
Cannot read '...\Inventory_analysis_dashboard.SemanticModel\model.bim'.
Missing required artifact 'model.bim'.
```

A throwaway working copy was made under
`C:\Users\ADMIN\AppData\Local\Temp\opencode\pbip_build\Inventory_analysis_dashboard\`
(repo copy not modified) and normalized so Desktop 2.161.851.0 accepted the TMDL
model. Edits in that working copy:

1. `pDataFolder` → full path of the repo's
   `powerbi\Inventory_analysis_dashboard\Data` folder (the supplied PBIP has
   `C:\Inventory_analysis_dashboard\Data`).
2. TMDL indentation converted from 2 spaces to tabs; 6 table `.tmdl` files moved
   from `SemanticModel/definition/` into `SemanticModel/definition/tables/`.
3. Added `SemanticModel/definition/database.tmdl` (`compatibilityLevel: 1550`).
4. Set `SemanticModel/definition.pbism` to `{"version": "4.0", "settings": {}}`.
5. Stripped the UTF-8 BOM from `model.tmdl`.
6. `Report/definition/report.json`: replaced `baseTheme.version` with a
   `reportVersionAtImport` object (`visual`/`report`/`page` = `1.0.0`).

These edits were applied only to the temporary copy used to open/refresh/save.
They are recorded for reproducibility; they are **not** claimed to be the only
possible fixes or a Microsoft-documented repair procedure.

## Conversion steps (as executed)

1. Launched Power BI Desktop 2.161.851.0 (`pbidesktop.exe`) on the normalized
   working copy of `Inventory_analysis_dashboard.pbip`.
2. Project opened as `Inventory_analysis_dashboard` (Data Pane showed all six
   tables). Refresh loaded the CSVs via the `pDataFolder` parameter; the six
   tables evaluated without error.
3. **File → Save as → Browse this device**; selected file type
   **`Power BI file (*.pbix)`**; file name
   `C:\Users\ADMIN\OneDrive\Desktop\Inventory_Stock_Out_Analysis\powerbi\inventory_stockout_dashboard.pbix`;
   saved.
4. Reopened the saved PBIX from disk in a fresh Power BI Desktop process
   (window title `inventory_stockout_dashboard`) and verified the content both
   in the UI and through the local Analysis Services workspace (`msmdsrv`) with
   DAX/DMV queries.

## Output file

| Property | Value |
|---|---|
| Path | `powerbi/inventory_stockout_dashboard.pbix` |
| Size | 2,054,294 bytes |
| SHA-256 | `a826928758bc4e5cc15791fd0ba545b28200d7f2c20252ed3030d9125950f8da` |
| Saved | 2026-12-27 19:52 local time |
| ZIP integrity | `zipfile.testzip()` → `None` (OK) |
| ZIP entries | 11 |

ZIP entries: `Version` (8 B), `[Content_Types].xml` (501 B),
`DiagramLayout` (2,146 B), `Settings` (276 B), `Metadata` (192 B),
`Report/definition/version.json` (140 B), `Report/definition/report.json`
(565 B), `Report/definition/pages/pages.json` (191 B),
`Report/definition/pages/InventoryOverview/page.json` (227 B),
`SecurityBindings` (454 B), `DataModel` (2,050,427 B, XPress9 backup containing
the imported data). `Metadata` records `"CreatedFrom":"Cloud"` and release
`2026.12`.

## Verified contents after reopening the PBIX

### Report

- **1 page:** `InventoryOverview`, display name **Inventory Overview**,
  1280 × 720, FitToPage.
- **0 visuals** — `page.json` has no `visualContainers`.
- No new pages, visuals, slicers, or bookmarks were added by the conversion.

### Tables and row counts

| Table | Rows |
|---|---:|
| `cleaned_inventory` | 399 |
| `cleaned_products` | 20 |
| `cleaned_purchase_orders` | 71 |
| `cleaned_sales` | 73,100 |
| `cleaned_warehouses` | 20 |
| `dim_date` | 731 |

Row counts match the six `data/cleaned/*.csv` files exactly.

Power BI Desktop additionally created its standard hidden auto date/time
objects during open/save: 1 `DateTableTemplate_*` table and 5
`LocalDateTable_*` tables, plus 5 automatic date relationships. Model metadata
therefore lists **14 relationships total = 9 user-defined relationships from
the supplied PBIP + 5 Desktop auto date/time relationships**.

### Measures (12 supplied measures; expressions preserved)

| Table | Measure | DAX expression (as stored in the PBIX) |
|---|---|---|
| `cleaned_inventory` | `Current Stock` | `SUM('cleaned_inventory'[current_stock])` |
| `cleaned_inventory` | `Stock On Order` | `SUM('cleaned_inventory'[on_order_qty])` |
| `cleaned_inventory` | `Inventory Records` | `COUNTROWS('cleaned_inventory')` |
| `cleaned_purchase_orders` | `Purchase Orders Count` | `COUNTROWS('cleaned_purchase_orders')` |
| `cleaned_purchase_orders` | `Ordered Quantity` | `SUM('cleaned_purchase_orders'[ordered_qty])` |
| `cleaned_purchase_orders` | `Received Quantity` | `SUM('cleaned_purchase_orders'[received_qty])` |
| `cleaned_sales` | `Net Sales Value` | `SUMX('cleaned_sales', 'cleaned_sales'[units_sold] * 'cleaned_sales'[price] * (1 - DIVIDE('cleaned_sales'[discount], 100)))` |
| `cleaned_sales` | `Total Units Sold` | `SUM('cleaned_sales'[units_sold])` |
| `cleaned_sales` | `Total Sales Records` | `COUNTROWS('cleaned_sales')` |
| `cleaned_sales` | `Average Selling Price` | `AVERAGE('cleaned_sales'[price])` |
| `cleaned_sales` | `Total Ordered Units` | `SUM('cleaned_sales'[units_ordered])` |
| `cleaned_sales` | `Average Discount` | `AVERAGE('cleaned_sales'[discount])` |

No ROP, safety-stock, stock-cover, or alert measures are present.

### DAX results vs cleaned CSVs (Python/Pandas)

Queried from the reopened PBIX through its local Analysis Services workspace
(`EVALUATE ROW(...)`); Python values computed independently from
`data/cleaned/*.csv`.

| Measure | PBIX DAX value | Python value (cleaned CSV) | Match |
|---|---:|---:|---|
| Current Stock | 862,403 | 862,403 | yes |
| Stock On Order | 24,236 | 24,236 | yes |
| Inventory Records | 399 | 399 | yes |
| Net Sales Value | 494,971,374.9485 | 494,971,374.94850004 (₹494,971,374.95 displayed) | yes (float tolerance) |
| Total Units Sold | 9,975,582 | 9,975,582 | yes |
| Total Sales Records | 73,100 | 73,100 | yes |
| Average Selling Price | 55.1351082079343 | 55.13510820793433 | yes (float tolerance) |
| Total Ordered Units | 8,041,327 | 8,041,327 | yes |
| Average Discount | 10.0095075239398 | 10.009507523939808 | yes (float tolerance) |
| Purchase Orders Count | 71 | 71 | yes |
| Ordered Quantity | 7,802 | 7,802 | yes |
| Received Quantity | 3,315 | 3,315 | yes |

Note: `Total Ordered Units` (8,041,327) sums `cleaned_sales[units_ordered]`;
`Ordered Quantity` (7,802) sums `cleaned_purchase_orders[ordered_qty]`. Both are
supplied measures and are different columns/tables.

## What this PBIX does and does not contain

**Does:** open standalone in Power BI Desktop with the imported snapshot;
contain the six supplied tables with row counts matching `data/cleaned/`; keep
the 12 supplied KPI measures; keep the 9 supplied user relationships; represent
the supplied report's blank `Inventory Overview` page.

**Does not:** add report visuals/pages (the PBIP had none); add ROP, safety
stock, stock-cover, alert-type or other DAX measures from `docs/P12`; provide a
4-page dashboard per SRS FR18/AC08; represent a Power BI-exported PDF or PBIX
screenshots; publish the report. The supplied dashboard PDF
(`powerbi/detailed_dashboard_export.pdf`, 3 pages, ReportLab) and 11 visual PNGs
(`powerbi/visuals/`) remain separate user-supplied artifacts and were not
derived from this PBIX.

## Refresh note

The PBIX stores imported data, so opening it does not require the CSVs. The
embedded `pDataFolder` parameter points to
`C:\Users\ADMIN\OneDrive\Desktop\Inventory_Stock_Out_Analysis\powerbi\Inventory_analysis_dashboard\Data`
on this machine. To **Refresh** on another machine (or after moving the repo),
re-point `pDataFolder` to that machine's `powerbi/Inventory_analysis_dashboard/Data`
(or `data/cleaned`) folder first. Refresh was not re-run from a second machine.

## Reproduce

The raw verification record is in `reports/pbix_verification.json`. The supplied
PBIP itself remains unchanged; the normalization edits listed above apply to the
temporary working copy only.

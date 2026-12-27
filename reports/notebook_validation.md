# Notebook validation — `notebooks/exploratory_analysis.ipynb`

**Run:** 2026-12-27 18:10:19 +05:30 · Python 3.11.9 · pandas 3.0.5 · matplotlib 3.11.2
**Input:** user-supplied `Inventory_Analysis_Dashboard_Full.ipynb`
(SHA-256 `16a735096f33bd163d556057507869c7f99043598448a148498d194871c8aeee`,
preserved unchanged at `docs/originals/Inventory_Analysis_Dashboard_Full.ipynb`).
**Working copy:** `notebooks/exploratory_analysis.ipynb` — CSV paths adapted to locate
`data/cleaned/` from the repo root or `notebooks/`; analytical code unchanged.
**Execution:** 9/9 code cells executed; 6 figures embedded; 0 errors.
Machine-readable evidence: `reports/notebook_validation.json`.

## Actual notebook output (text cells)

```text
Using cleaned CSVs from: C:\Users\ADMIN\OneDrive\Desktop\Inventory_Stock_Out_Analysis\data\cleaned

Net Sales Value: ₹494,971,374.95
Total Units Sold: 9,975,582
Total Sales Records: 73,100
Average Selling Price: ₹55.14
Current Stock: 862,403
Purchase Orders: 71
Ordered Quantity: 7,802
Received Quantity: 3,315

                    orders  ordered_qty  received_qty
po_status
CANCELLED               15         1420             0
ORDERED                 17         1825             0
PARTIALLY_RECEIVED      21         2554          1312
RECEIVED                18         2003          2003

Sales rows: 73100
Inventory rows: 399
Warehouse rows: 20
Product rows: 20
Purchase order rows: 71
Date dimension rows: 731
Product IDs in product file: 20
Missing safety stock: 1
Synthetic purchase orders: 71
Synthetic inventory rows: 399
Synthetic warehouse rows: 20
```

## Cross-check against the user-supplied PDF

`powerbi/detailed_dashboard_export.pdf` (3 pages) reports the same KPI totals:
Net Sales Value ₹494,971,374.95 (dashboard: ₹494.97M), Total Units Sold 9,975,582
(9.98M), 73,100 sales records, 71 purchase orders, ordered quantity 7,802, received
quantity 3,315, and the same PO-status table. The notebook run matches all of them.
`notebooks/Inventory_Analysis_Notebook_Full.pdf` likewise matches.

## Notes / honesty

- One missing `safety_stock` value exists in `cleaned_inventory.csv` and is reported
  by the notebook; the notebook does **not** include the ROP/safety-stock calculations.
- The 7 chart PNGs and 4 KPI-card PNGs in `powerbi/visuals/` were supplied by the
  user in `Inventory_Dashboard_Visuals_Full.zip`; they are supplied visual exports,
  not screenshots of a `.pbix` dashboard. The dashboard PDF is at
  `powerbi/detailed_dashboard_export.pdf` (3 pages).
- The working notebook's labels use `₹` as supplied by the user; the raw Kaggle
  dataset does not itself document a currency.

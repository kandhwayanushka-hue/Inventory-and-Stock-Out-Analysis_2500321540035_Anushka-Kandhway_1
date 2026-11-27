# P6 — Data Quality Report

- Run (UTC): `2026-11-27T10:14:10Z`

Cleaning rules: `docs/P6_cleaning_rules.md`. Original raw + uncleaned staging untouched. Invalid rows are QUARANTINED to `data/quarantine/`, never silently deleted. Every action is in `reports/data_cleaning_log.csv`.

## Inputs (combined uncleaned)

- `products`: 20
- `warehouses`: 20
- `suppliers`: 8
- `sales`: 73100
- `inventory`: 400
- `purchase_orders`: 72

## Outputs (data/cleaned)

- `cleaned_products.csv`: 20
- `cleaned_warehouses.csv`: 20
- `cleaned_suppliers.csv`: 8
- `cleaned_sales.csv`: 73100
- `cleaned_inventory.csv`: 399
- `cleaned_purchase_orders.csv`: 71
- `dim_date.csv`: 731

## Quarantined rows

- `inventory` `INV-03`: 1 row(s) -> `data\quarantine\inventory_INV-03.csv`
- `purchase_orders` `PO-03`: 1 row(s) -> `data\quarantine\purchase_orders_PO-03.csv`

## Notes

- sales: 360 zero-sales rows KEPT (units_sold=0 is valid; drives NO_DEMAND analysis)
- inventory: 1 raw synthetic safety_stock NULL kept + flagged; safety stock is NOT sourced from it - computed SS = 1.65*sigma_D*sqrt(LT) in SQL/Python

## Known preserved-from-source facts

- Raw Kaggle rows contain no nulls and no negative units sold; raw Kaggle zero-sales rows = 360 (kept).
- Synthetic injected raw anomalies are caught here: 1 negative `current_stock`, 1 NULL `safety_stock` (kept+flagged per INV-08), 1 `receipt_date < order_date`.

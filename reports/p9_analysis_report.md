# P9 â€” Analysis Report (Python mirror)

- Analysis window: `2022-01-01` .. `2024-01-01` (731 days)
- Grain: `product_id x warehouse_id`; Z = `1.65`; sigma = sample (ddof=1); SS = 1.65*sigma_D*sqrt(LT); ROP = ADD*LT + SS

## KPIs (actual outputs of this run)

```json
{
  "analysis_window": [
    "2022-01-01",
    "2024-01-01"
  ],
  "total_products": 20,
  "total_warehouses": 20,
  "total_suppliers": 8,
  "total_sales_transactions": 73100,
  "total_units_sold": 9975582,
  "total_stock_quantity": 862403,
  "total_on_order_qty": 24236,
  "alert_counts": {
    "HEALTHY": 238,
    "WARNING_BELOW_ROP": 161
  },
  "products_requiring_replenishment_rows": 161,
  "critical_zero_stock_rows": 0,
  "warning_below_rop_rows": 161,
  "no_demand_rows": 0,
  "healthy_rows": 238,
  "z_score": 1.65,
  "grain": "product_id x warehouse_id",
  "demand_window_days": 731,
  "zero_sales_transactions": 360,
  "purchase_orders": 71,
  "sigma_status_counts": {
    "OK": 399
  },
  "mean_lead_time_days": 8.75,
  "note": "Python executed + tested (35 unit tests). Oracle SQL parity is authored but NOT executed in this environment; verify in Oracle SQL Developer. NOT a claim that Oracle was executed."
}
```

## Outputs

- `data/powerbi_exports/*.csv` â€” Python mirror with exact Oracle view column names
- `reports/python_kpi_summary.json`, `docs/rop_manual_verification_10_skus.md`, `reports/charts/*.png`
- Oracle parity: run `sql/07_create_views.sql` + `sql/08_stock_alert_procedure.sql` in Oracle and compare (see `reports/p10_*`, `reports/p15_testing`). **Oracle was NOT executed in this environment** (no Oracle client/server available); statuses are NOT EXECUTED.

## Notes

- `sigma_status` = INSUFFICIENT_DATA when demand_observations < 2 -> sigma treated as 0 -> SS=0.
- `NO_DEMAND` (ADD=0) is informational and takes precedence over stock checks.
- `stock_cover_days` NULL when ADD=0 (NO_DEMAND).

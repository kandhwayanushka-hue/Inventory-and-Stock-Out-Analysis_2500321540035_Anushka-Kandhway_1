# Data Dictionary

Consistent `lower_snake_case`. Original Kaggle headers shown. `data_source`
(kaggle/synthetic), `is_synthetic` (0/1), `warehouse_is_synthetic` (0/1).
Oracle types per `sql/01_create_tables.sql`. **No invented columns.**
Calculated fields are NOT stored on base tables; they live in views.

## Raw Kaggle `retail_store_inventory.csv` (original, untouched)
| Original | renamed | type | meaning |
|---|---|---|---|
| Date | sale_date | DATE | day of record (ISO; 2022-01-01..2024-01-01) |
| Store ID | store_id | VARCHAR2 | Kaggle store S001..S005 |
| Product ID | product_id | VARCHAR2 | P0001..P0020 |
| Category | category | VARCHAR2 | transaction-level (varies per row!) |
| Region | region | VARCHAR2 | North/South/East/West |
| Inventory Level | inventory_level | NUMBER | Kaggle on-hand at row (not our inventory) |
| Units Sold | units_sold | NUMBER | 0 allowed; 360 zero-sales; <0 invalid |
| Units Ordered | units_ordered | NUMBER | Kaggle ordered qty |
| Demand Forecast | demand_forecast | NUMBER(12,4) | Kaggle forecast (not our ADD) |
| Price | price | NUMBER(12,4) | transaction-level price |
| Discount | discount | NUMBER(12,4) | discount |
| Weather Condition | weather_condition | VARCHAR2 | Sunny/Rainy/Cloudy/Snowy |
| Holiday/Promotion | holiday_promotion | NUMBER(1) | 0/1 |
| Competitor Pricing | competitor_pricing | NUMBER(12,4) | competitor price |
| Seasonality | seasonality | VARCHAR2 | Spring/Summer/Autumn/Winter |

## `products`
product_id PK (VARCHAR2) Â· data_source Â· is_synthetic. *(No name/category/price
- source lacks stable per-product value; nothing invented.)*

## `warehouses` (synthetic)
warehouse_id PK WH001..WH020 Â· store_id Â· region Â· warehouse_name Â· city Â·
capacity_units NUMBER Â· data_source Â· is_synthetic.

## `suppliers` (synthetic)
supplier_id PK SUP001..SUP008 Â· supplier_name Â· **lead_time_days** NUMBER(5)>0
(LT days) Â· contact_email Â· payment_terms_days Â· supplier_rating NUMBER(3,2) Â·
data_source Â· is_synthetic Â· lead_time_days_flag (OK/INVALID).

## `sales`
sale_id PK (added documented surrogate) Â· sale_date DATE Â· store_id Â·
product_id FK Â· category Â· region Â· warehouse_id FK (synthetic) Â·
inventory_level Â· units_sold NUMBER(10)>=0 Â· units_ordered Â· demand_forecast Â·
price Â· discount Â· weather_condition Â· holiday_promotion 0/1 Â·
competitor_pricing Â· seasonality Â· data_source(kaggle) Â· is_synthetic(0) Â·
warehouse_is_synthetic(1). UQ(sale_date,store_id,product_id,warehouse_id).

## `inventory` (synthetic snapshot; grain productÃ—warehouseÃ—snapshot)
inventory_id PK Â· product_id FK Â· warehouse_id FK Â· supplier_id FK Â·
snapshot_date DATE Â· **current_stock** NUMBER(12)>=0 Â· on_order_qty NUMBER(12)>=0 Â·
safety_stock NUMBER(12,4) *(raw synthetic; informational only; computed SS
recomputed)* Â· min_stock Â· max_stock Â· last_replenished_date Â· data_source Â·
is_synthetic(1) Â· safety_stock_source_flag (OK/MISSING_SOURCE_VALUE).
UQ(product_id,warehouse_id,snapshot_date).

## `purchase_orders` (synthetic)
po_id PK Â· po_number UQ Â· product_id FK Â· warehouse_id FK Â· supplier_id FK Â·
order_date Â· expected_receipt_date Â· receipt_date (>=order_date; null if open) Â·
ordered_qty >0 Â· received_qty >=0 <=ordered_qty Â· po_status
(ORDERED/PARTIALLY_RECEIVED/RECEIVED/CANCELLED) Â· data_source Â· is_synthetic.

## `dim_date`
date_id PK (YYYYMMDD) Â· full_date UQ Â· day Â· day_name Â· day_of_week 1-7 Â·
is_weekend 0/1 Â· week_of_year Â· month Â· month_name Â· month_start_date Â·
quarter 1-4 Â· year. (731 rows this dataset.)

## `stock_alerts` (PL/SQL output)
alert_id PK (seq) Â· run_id Â· product_id FK Â· warehouse_id FK Â· supplier_id FK Â·
**alert_type** (NO_DEMAND/CRITICAL_ZERO_STOCK/WARNING_BELOW_ROP/HEALTHY) Â·
current_stock Â· avg_daily_demand NUMBER(18,4) Â· sigma_d NUMBER(18,4) Â·
sigma_status (OK/INSUFFICIENT_DATA) Â· safety_stock NUMBER(18,4) Â·
reorder_point NUMBER(18,4) Â· stock_cover_days NUMBER(18,4) Â· lead_time_days Â·
needs_replenishment 0/1 Â· generated_at DATE Â· generated_by.

## Calculated fields (views; NOT stored on base tables; 4-dp display only)
`v_inventory_reorder` / `v_stock_alerts` (grain productÃ—warehouse):
total_units_sold, observed_days, demand_observations, **avg_daily_demand**,
**sigma_d**, sigma_status, **safety_stock**, **reorder_point**,
**stock_cover_days**, **alert_type**, needs_replenishment.
`v_daily_demand`, `v_monthly_sales`, `v_product_sales`, `v_category_sales`,
`v_supplier_lead_times`, `v_product_summary`, `v_sales`, `v_dim_date`, ...
(see `sql/07_create_views.sql`, `docs/project_decisions.md`).
Python mirror exports use identical column names (`data/powerbi_exports/`).

## Quarantine / provenance
`data/quarantine/*.csv` invalid rows + rule id; `reports/data_cleaning_log.csv`;
nothing silently deleted; raw Kaggle SHA-256 `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468`.

- lert_execution_log (SRS FR15): log_id PK · run_id · run_timestamp · target_snapshot_date · rows_processed · alerts_upserted · execution_status(SUCCESS/FAILED) · error_code · error_message.

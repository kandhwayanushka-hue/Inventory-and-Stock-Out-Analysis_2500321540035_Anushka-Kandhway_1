# P7 â€” Database Design + ER Diagram (Oracle SQL/PL/SQL)

Reconstructed, normalized 3NF-style star-ish schema, consistent naming,
applied per locked project decisions. **Suitable for a 2nd-year B.Tech student.**
**Not executed** (see `docs/P18_final_audit.md`); run `sql/*.sql` in Oracle.
Scripts: `sql/01_create_tables.sql`, `02_create_constraints.sql`,
`03_create_sequences.sql`, `04_load_data.sql`, `05_verify_data.sql`,
`07_create_views.sql`, `08_stock_alert_procedure.sql`, `06_analysis_queries.sql`.

## Entity list (8 tables + views)
1. `dim_date` (PK date_id) â€” date dimension.
2. `products` (PK product_id) â€” 20 Kaggle products; nothing invented.
3. `warehouses` (PK warehouse_id) â€” synthetic 20; store_id + region mapping.
4. `suppliers` (PK supplier_id) â€” synthetic 8; `lead_time_days`.
5. `sales` (PK sale_id; FK product_id, warehouse_id) â€” Kaggle; warehouse synthetic mapping; `units_sold>=0`.
6. `inventory` (PK inventory_id; FK product, warehouse, supplier) â€” synthetic snapshot; `current_stock>=0`; raw `safety_stock` informational.
7. `purchase_orders` (PK po_id; UQ po_number; FK product, warehouse, supplier) â€” synthetic.
8. `stock_alerts` (PK alert_id; FK product, warehouse, supplier) â€” PL/SQL output; locked alert_type; exact 4 labels.

## Primary / foreign keys
- `dim_date.date_id`; `products.product_id`; `warehouses.warehouse_id`;
  `suppliers.supplier_id`; `sales.sale_id`; `inventory.inventory_id`;
  `purchase_orders.po_id`; `stock_alerts.alert_id`.
- FKs: salesâ†’products, salesâ†’warehouses; inventoryâ†’products/warehouses/suppliers;
  purchase_ordersâ†’products/warehouses/suppliers; stock_alertsâ†’products/warehouses/suppliers.
- UNIQUE: dim_date.full_date; purchase_orders.po_number; sales(sale_date,
  store_id, product_id, warehouse_id); inventory(product_id, warehouse_id, snapshot_date).
- CHECK: see `sql/02_create_constraints.sql` (synthetic flags 0/1; units>=0;
  current_stock>=0; received<=ordered; receipt>=order; lead_time>0; statuses;
  alert labels; quarter 1-4; weekend 0/1). NOT NULL on required columns.

## Cardinalities
- products 1â€”N sales; warehouses 1â€”N sales; products 1â€”N inventory;
  warehouses 1â€”N inventory; suppliers 1â€”N inventory; suppliers 1â€”N purchase_orders;
  products 1â€”N purchase_orders; warehouses 1â€”N purchase_orders;
  dim_date 1â€”N sales (via sale_date); products/warehouses/suppliers 1â€”N stock_alerts.
- inventory grain productÃ—warehouse(+snapshot); reorder grain productÃ—warehouse.

## Normalization
3NF: no repeating groups; atomic values; PK uniquely identifies row; non-key
attrs depend on PK only. Category/price/weather are **transaction-level** in
`sales` (NOT product attributes â€” source has no stable per-product value);
synthetic supplier attrs in `suppliers`; synthetic warehouse attrs in
`warehouses`; no calculated fields stored on base tables (ADD/SS/ROP/alerts
live in views/stock_alerts); `dim_date` avoids date-part repetition.
Star-schema friendly for Power BI: `dim_date` + dimension tables + `v_sales` facts.

## Oracle specifics
- `NUMBER(p,s)`; `VARCHAR2(n CHAR)`; `DATE` (no TZ); `NULL` for unknown
  (NVL/COALESCE); `STDDEV_SAMP`; `SQRT`; `NULLIF`; `LISTAGG`; sequences
  `seq_alert_id`; `ROWNUM` paging; **reserved word `ADD` -> `avg_daily_demand`**;
  `CHECK`/`UNIQUE`/`FK`; `CREATE OR REPLACE VIEW`; PL/SQL `BEGIN...EXCEPTION
  WHEN OTHERS...RAISE_APPLICATION_ERROR`; `COMMIT/ROLLBACK`. CSV load order
  parentsâ†’children; NLS_DATE_FORMAT `YYYY-MM-DD`. Not SQLite/MySQL.

## Mermaid ER diagram
```mermaid
erDiagram
    DIM_DATE ||--o{ SALES : "sale_date = full_date"
    PRODUCTS ||--o{ SALES : product_id
    WAREHOUSES ||--o{ SALES : warehouse_id
    PRODUCTS ||--o{ INVENTORY : product_id
    WAREHOUSES ||--o{ INVENTORY : warehouse_id
    SUPPLIERS ||--o{ INVENTORY : supplier_id
    PRODUCTS ||--o{ PURCHASE_ORDERS : product_id
    WAREHOUSES ||--o{ PURCHASE_ORDERS : warehouse_id
    SUPPLIERS ||--o{ PURCHASE_ORDERS : supplier_id
    PRODUCTS ||--o{ STOCK_ALERTS : product_id
    WAREHOUSES ||--o{ STOCK_ALERTS : warehouse_id
    SUPPLIERS ||--o{ STOCK_ALERTS : supplier_id

    DIM_DATE {
        number date_id PK
        date full_date UK
        number day
        varchar2 day_name
        number day_of_week
        number is_weekend
        number week_of_year
        number month
        varchar2 month_name
        date month_start_date
        number quarter
        number year
    }
    PRODUCTS {
        varchar2 product_id PK
        varchar2 data_source
        number is_synthetic
    }
    WAREHOUSES {
        varchar2 warehouse_id PK
        varchar2 store_id
        varchar2 region
        varchar2 warehouse_name
        varchar2 city
        number capacity_units
        varchar2 data_source
        number is_synthetic
    }
    SUPPLIERS {
        varchar2 supplier_id PK
        varchar2 supplier_name
        number lead_time_days
        varchar2 contact_email
        number payment_terms_days
        number supplier_rating
        varchar2 data_source
        number is_synthetic
        varchar2 lead_time_days_flag
    }
    SALES {
        varchar2 sale_id PK
        date sale_date FK
        varchar2 store_id
        varchar2 product_id FK
        varchar2 category
        varchar2 region
        varchar2 warehouse_id FK
        number inventory_level
        number units_sold
        number units_ordered
        number demand_forecast
        number price
        number discount
        varchar2 weather_condition
        number holiday_promotion
        number competitor_pricing
        varchar2 seasonality
        varchar2 data_source
        number is_synthetic
        number warehouse_is_synthetic
    }
    INVENTORY {
        varchar2 inventory_id PK
        varchar2 product_id FK
        varchar2 warehouse_id FK
        varchar2 supplier_id FK
        date snapshot_date
        number current_stock
        number on_order_qty
        number safety_stock
        number min_stock
        number max_stock
        date last_replenished_date
        varchar2 data_source
        number is_synthetic
        varchar2 safety_stock_source_flag
    }
    PURCHASE_ORDERS {
        varchar2 po_id PK
        varchar2 po_number UK
        varchar2 product_id FK
        varchar2 warehouse_id FK
        varchar2 supplier_id FK
        date order_date
        date expected_receipt_date
        date receipt_date
        number ordered_qty
        number received_qty
        varchar2 po_status
        varchar2 data_source
        number is_synthetic
    }
    STOCK_ALERTS {
        number alert_id PK
        varchar2 run_id
        varchar2 product_id FK
        varchar2 warehouse_id FK
        varchar2 supplier_id FK
        varchar2 alert_type
        number current_stock
        number avg_daily_demand
        number sigma_d
        varchar2 sigma_status
        number safety_stock
        number reorder_point
        number stock_cover_days
        number lead_time_days
        number needs_replenishment
        number recommended_order_qty
        date generated_at
        varchar2 generated_by
    }
```

## Reorder-point + alert view (computed, not stored on base tables)
`v_inventory_reorder` (grain productÃ—warehouse) computes ADD, sigma_D,
sigma_status, SS, ROP, stock_cover_days, alert_type, needs_replenishment with
locked formulas. `v_stock_alerts`, `v_monthly_sales`, `v_product_sales`,
`v_category_sales`, `v_supplier_lead_times`, `v_product_summary`, `v_sales`,
`v_dim_date`, `v_purchase_orders`, etc. for Power BI. PL/SQL
`sp_generate_stock_alerts` materializes `stock_alerts`. Column names match
Python mirror exports (`docs/data_dictionary.md`).

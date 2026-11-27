/* ============================================================================
   P8 - Oracle data loading (04_load_data.sql)
   Source CSVs: data/cleaned/*.csv  (comma-separated, UTF-8, header row, ISO dates)
   Original raw + combined_*_uncleaned are NOT loaded; invalid rows were
   quarantined to data/quarantine/ by P6 (never silently deleted).
   Load ORDER: parents before children.
     dim_date -> products -> warehouses -> suppliers -> sales -> inventory -> purchase_orders
   Two beginner-friendly options. NOT EXECUTED in this environment.

   -------------------------------------------------------------------------
   OPTION A: Oracle SQL Developer GUI "Import Data" (recommended for students)
   -------------------------------------------------------------------------
   For each table (in the load order above):
     1. Right-click table -> Data -> Import Data...
     2. Choose the matching data/cleaned/*.csv
     3. Confirm column mapping (CSV header names match table columns; skip header row)
     4. Date format: YYYY-MM-DD ; Decimal separator: '.' ; Encoding UTF-8
     5. Finish, then check row counts with sql/05_verify_data.sql
   CSV -> table map:
     data/cleaned/dim_date.csv            -> dim_date
     data/cleaned/cleaned_products.csv    -> products
     data/cleaned/cleaned_warehouses.csv  -> warehouses
     data/cleaned/cleaned_suppliers.csv   -> suppliers
     data/cleaned/cleaned_sales.csv       -> sales
     data/cleaned/cleaned_inventory.csv   -> inventory
     data/cleaned/cleaned_purchase_orders.csv -> purchase_orders

   -------------------------------------------------------------------------
   OPTION B: SQL*Loader (sqlldr) command line
   -------------------------------------------------------------------------
   Set NLS before loading (any shell):
     NLS_DATE_FORMAT=YYYY-MM-DD  NLS_LANG=AMERICAN_AMERICA.AL32UTF8
   Example per table (see generated control files note below):
     sqlldr userid=YOUR_USER/YOUR_PASSWORD@YOUR_TNS control=sales.ctl log=sales.log bad=sales.bad
   Control-file sketch for sales (save as sales.ctl); other tables analogous:
     LOAD DATA
     INFILE 'data/cleaned/cleaned_sales.csv'
     APPEND INTO TABLE sales
     FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
     ( sale_id, sale_date DATE "YYYY-MM-DD", store_id, product_id, category, region,
       warehouse_id, inventory_level, units_sold, units_ordered, demand_forecast,
       price, discount, weather_condition, holiday_promotion, competitor_pricing,
       seasonality, data_source, is_synthetic, warehouse_is_synthetic )
   NULLIF for nullable fields, e.g.  safety_stock NULLIF safety_stock=BLANKS
   ============================================================================ */

/* After loading, verify integrity (and stock_alerts is populated later in P9): */
-- @sql/05_verify_data.sql
/* Then create views + run PL/SQL: */
-- @sql/07_create_views.sql
-- @sql/08_stock_alert_procedure.sql
-- EXEC sp_generate_stock_alerts;

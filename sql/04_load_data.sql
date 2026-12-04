/* ============================================================================
   P8 - Oracle data loading (04_load_data.sql)
   -------------------------------------------------------------------------
   IMPORTANT HONEST NOTE: this script is INSTRUCTIONS, not executable SQL.
   Running it as-is does NOT load data and does NOT error - it is all comments.
   Choose ONE loading method below. CSVs: data/cleaned/*.csv (header + ISO dates).
   Tables must exist + constraints applied first:
     @sql/00_drop_all.sql (optional rebuild) -> @sql/01_create_tables.sql ->
     @sql/02_create_constraints.sql -> @sql/03_create_sequences.sql
   Load ORDER: parents before children:
     dim_date -> products -> warehouses -> suppliers -> sales -> inventory -> purchase_orders
   Do NOT load quarantined rows (data/quarantine/); raw + *_uncleaned NOT loaded.
   Credentials are NEVER in this repo. NOT executed in this environment.

   -------------------------------------------------------------------------
   OPTION A (recommended for students): Oracle SQL Developer GUI "Import Data"
   -------------------------------------------------------------------------
   For each table (load order above):
     1. Right-click table -> Data -> Import Data...
     2. Choose matching data/cleaned/*.csv
     3. Confirm column mapping (CSV headers match table columns; SKIP header row)
     4. Date format YYYY-MM-DD ; decimal '.' ; UTF-8 ; empty -> NULL
     5. Finish. Then @sql/05_verify_data.sql
   CSV -> table map:
     data/cleaned/dim_date.csv -> dim_date
     data/cleaned/cleaned_products.csv -> products
     data/cleaned/cleaned_warehouses.csv -> warehouses
     data/cleaned/cleaned_suppliers.csv -> suppliers
     data/cleaned/cleaned_sales.csv -> sales
     data/cleaned/cleaned_inventory.csv -> inventory
     data/cleaned/cleaned_purchase_orders.csv -> purchase_orders

   -------------------------------------------------------------------------
   OPTION B: SQL*Loader - ready control files in sql/load/
   -------------------------------------------------------------------------
   See sql/load/README.md + sql/load/*.ctl
     Windows: sql\load\load_all.bat
     Unix   : sh sql/load/load_all.sh
   Set NLS_DATE_FORMAT=YYYY-MM-DD, NLS_LANG=AMERICAN_AMERICA.AL32UTF8.
   sqlldr userid=USER/PASS@TNS control=sql/load/sales.ctl log=... bad=...
   Check *.log + *.bad. Credentials from env; never hardcoded.
   (Nullable fields use NULLIF ...=BLANKS in the .ctl; e.g. receipt_date,
    safety_stock. inventory `safety_stock` raw NULL allowed.)
   ============================================================================ */

/* After loading, verify integrity (stock_alerts filled later in P9): */
-- @sql/05_verify_data.sql
/* Then create views + run PL/SQL: */
-- @sql/07_create_views.sql
-- @sql/08_stock_alert_procedure.sql
-- EXEC sp_generate_stock_alerts;

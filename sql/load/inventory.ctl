LOAD DATA
INFILE 'data/cleaned/cleaned_inventory.csv'
SKIP 1
APPEND INTO TABLE inventory
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( inventory_id, product_id, warehouse_id, supplier_id, snapshot_date DATE "YYYY-MM-DD",
  current_stock, on_order_qty, safety_stock NULLIF safety_stock=BLANKS,
  min_stock, max_stock, last_replenished_date DATE "YYYY-MM-DD" NULLIF last_replenished_date=BLANKS,
  data_source, is_synthetic, safety_stock_source_flag )

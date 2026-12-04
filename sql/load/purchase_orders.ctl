LOAD DATA
INFILE 'data/cleaned/cleaned_purchase_orders.csv'
SKIP 1
APPEND INTO TABLE purchase_orders
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( po_id, po_number, product_id, warehouse_id, supplier_id,
  order_date DATE "YYYY-MM-DD",
  expected_receipt_date DATE "YYYY-MM-DD" NULLIF expected_receipt_date=BLANKS,
  receipt_date DATE "YYYY-MM-DD" NULLIF receipt_date=BLANKS,
  ordered_qty, received_qty, po_status, data_source, is_synthetic )

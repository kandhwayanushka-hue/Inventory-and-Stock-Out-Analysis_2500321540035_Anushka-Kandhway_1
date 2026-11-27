/* ============================================================================
   P8/P10 - Verification queries (05_verify_data.sql)
   Row counts vs expected, NULL checks, FK orphan checks, duplicate checks,
   MINUS cross-checks. NOT EXECUTED here; run in Oracle SQL Developer.
   Expected counts from THIS repo's pipeline (reports/p4b + p6):
     dim_date 731 | products 20 | warehouses 20 | suppliers 8 |
     sales 73100 | inventory 399 | purchase_orders 71
     (quarantined NOT loaded: 1 negative stock, 1 invalid PO, see data/quarantine)
   ============================================================================ */

/* ---- row counts ---- */
SELECT 'dim_date' tbl, COUNT(*) rows_cnt FROM dim_date
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'warehouses', COUNT(*) FROM warehouses
UNION ALL SELECT 'suppliers', COUNT(*) FROM suppliers
UNION ALL SELECT 'sales', COUNT(*) FROM sales
UNION ALL SELECT 'inventory', COUNT(*) FROM inventory
UNION ALL SELECT 'purchase_orders', COUNT(*) FROM purchase_orders
UNION ALL SELECT 'stock_alerts', COUNT(*) FROM stock_alerts
ORDER BY tbl;

/* ---- NULL checks on required columns ---- */
SELECT 'sales.product_id' chk, COUNT(*) FROM sales WHERE product_id IS NULL
UNION ALL SELECT 'sales.warehouse_id', COUNT(*) FROM sales WHERE warehouse_id IS NULL
UNION ALL SELECT 'sales.units_sold', COUNT(*) FROM sales WHERE units_sold IS NULL
UNION ALL SELECT 'sales.sale_date', COUNT(*) FROM sales WHERE sale_date IS NULL
UNION ALL SELECT 'inventory.current_stock', COUNT(*) FROM inventory WHERE current_stock IS NULL
UNION ALL SELECT 'inventory.supplier_id', COUNT(*) FROM inventory WHERE supplier_id IS NULL
UNION ALL SELECT 'purchase_orders.ordered_qty', COUNT(*) FROM purchase_orders WHERE ordered_qty IS NULL
UNION ALL SELECT 'suppliers.lead_time_days', COUNT(*) FROM suppliers WHERE lead_time_days IS NULL;

/* ---- invalid values that must NOT exist in cleaned tables ---- */
SELECT 'inventory.current_stock<0', COUNT(*) FROM inventory WHERE current_stock < 0
UNION ALL SELECT 'sales.units_sold<0', COUNT(*) FROM sales WHERE units_sold < 0
UNION ALL SELECT 'po.receipt<order', COUNT(*) FROM purchase_orders WHERE receipt_date < order_date
UNION ALL SELECT 'po.received>ordered', COUNT(*) FROM purchase_orders WHERE received_qty > ordered_qty
UNION ALL SELECT 'suppliers.lead_time_days<=0', COUNT(*) FROM suppliers WHERE lead_time_days <= 0;

/* ---- FK orphan checks (expect 0 rows everywhere) ---- */
SELECT 'sales->products' chk, COUNT(*) orphans FROM sales s
  WHERE NOT EXISTS (SELECT 1 FROM products p WHERE p.product_id = s.product_id)
UNION ALL SELECT 'sales->warehouses', COUNT(*) FROM sales s
  WHERE NOT EXISTS (SELECT 1 FROM warehouses w WHERE w.warehouse_id = s.warehouse_id)
UNION ALL SELECT 'inventory->products', COUNT(*) FROM inventory i
  WHERE NOT EXISTS (SELECT 1 FROM products p WHERE p.product_id = i.product_id)
UNION ALL SELECT 'inventory->warehouses', COUNT(*) FROM inventory i
  WHERE NOT EXISTS (SELECT 1 FROM warehouses w WHERE w.warehouse_id = i.warehouse_id)
UNION ALL SELECT 'inventory->suppliers', COUNT(*) FROM inventory i
  WHERE NOT EXISTS (SELECT 1 FROM suppliers s WHERE s.supplier_id = i.supplier_id)
UNION ALL SELECT 'po->products', COUNT(*) FROM purchase_orders po
  WHERE NOT EXISTS (SELECT 1 FROM products p WHERE p.product_id = po.product_id)
UNION ALL SELECT 'po->warehouses', COUNT(*) FROM purchase_orders po
  WHERE NOT EXISTS (SELECT 1 FROM warehouses w WHERE w.warehouse_id = po.warehouse_id)
UNION ALL SELECT 'po->suppliers', COUNT(*) FROM purchase_orders po
  WHERE NOT EXISTS (SELECT 1 FROM suppliers s WHERE s.supplier_id = po.supplier_id);

/* ---- duplicate checks (expect 0 rows) ---- */
SELECT product_id, COUNT(*) FROM products GROUP BY product_id HAVING COUNT(*) > 1;
SELECT warehouse_id, COUNT(*) FROM warehouses GROUP BY warehouse_id HAVING COUNT(*) > 1;
SELECT supplier_id, COUNT(*) FROM suppliers GROUP BY supplier_id HAVING COUNT(*) > 1;
SELECT sale_id, COUNT(*) FROM sales GROUP BY sale_id HAVING COUNT(*) > 1;
SELECT inventory_id, COUNT(*) FROM inventory GROUP BY inventory_id HAVING COUNT(*) > 1;
SELECT po_id, COUNT(*) FROM purchase_orders GROUP BY po_id HAVING COUNT(*) > 1;
SELECT po_number, COUNT(*) FROM purchase_orders GROUP BY po_number HAVING COUNT(*) > 1;
SELECT sale_date, store_id, product_id, warehouse_id, COUNT(*)
  FROM sales GROUP BY sale_date, store_id, product_id, warehouse_id HAVING COUNT(*) > 1;

/* ---- MINUS cross-check: sales in table vs expected natural keys from source ----
SELECT sale_date, store_id, product_id, warehouse_id FROM sales
MINUS
SELECT sale_date, store_id, product_id, warehouse_id FROM sales;   -- self-check placeholder
*/

/* ---- zero-sales sanity (expected 360 in this dataset) ---- */
SELECT COUNT(*) zero_sales_rows FROM sales WHERE units_sold = 0;

/* ---- provenance sanity ---- */
SELECT is_synthetic, COUNT(*) FROM sales GROUP BY is_synthetic;
SELECT warehouse_is_synthetic, COUNT(*) FROM sales GROUP BY warehouse_is_synthetic;
SELECT is_synthetic, COUNT(*) FROM inventory GROUP BY is_synthetic;

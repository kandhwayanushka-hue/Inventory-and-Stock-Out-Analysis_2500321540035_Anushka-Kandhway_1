/* ============================================================================
   P9 - Analytical queries (06_analysis_queries.sql)
   Run AFTER 07_create_views.sql. Oracle SQL. NOT EXECUTED in this environment.
   Explained in beginner-friendly language. Unrounded intermediates; display
   rounding (4 dp) applied only in the outermost SELECT of ROP checks.
   ============================================================================ */

/* 1. Total products */
SELECT COUNT(DISTINCT product_id) AS total_products FROM products;

/* 2. Total inventory (units on hand across warehouses + rows) */
SELECT COUNT(*) AS inventory_rows, NVL(SUM(current_stock),0) AS total_stock_units FROM inventory;

/* 3. Total sales quantity (+ transactions) */
SELECT NVL(SUM(units_sold),0) AS total_units_sold, COUNT(*) AS total_transactions FROM sales;

/* 4. Product-wise sales */
SELECT product_id, SUM(units_sold) AS total_units_sold, COUNT(*) AS transactions
FROM sales GROUP BY product_id ORDER BY total_units_sold DESC;

/* 5a. Daily sales trend */
SELECT sale_date, SUM(units_sold) AS units_sold
FROM sales GROUP BY sale_date ORDER BY sale_date;

/* 5b. Monthly sales trend */
SELECT TO_CHAR(sale_date,'YYYY-MM') AS year_month, SUM(units_sold) AS units_sold
FROM sales GROUP BY TO_CHAR(sale_date,'YYYY-MM') ORDER BY year_month;

/* 6. Average daily demand (ADD) per product x warehouse (full window; zero-sales days included) */
SELECT product_id, warehouse_id, total_units_sold, observed_days, demand_observations,
       ROUND(avg_daily_demand,4) AS avg_daily_demand,
       ROUND(NVL(sigma_d,0),4) AS sigma_d, sigma_status
FROM v_inventory_reorder ORDER BY product_id, warehouse_id;

/* 7. Current stock by product (and by product x warehouse) */
SELECT product_id, SUM(current_stock) AS total_current_stock FROM inventory GROUP BY product_id ORDER BY product_id;
SELECT product_id, warehouse_id, current_stock FROM inventory ORDER BY product_id, warehouse_id;

/* 8. Supplier lead times */
SELECT supplier_id, supplier_name, lead_time_days FROM suppliers ORDER BY lead_time_days DESC;
/* lead-time variation across suppliers */
SELECT COUNT(*) n, MIN(lead_time_days) min_lt, MAX(lead_time_days) max_lt,
       ROUND(AVG(lead_time_days),4) avg_lt, ROUND(STDDEV_SAMP(lead_time_days),4) sd_lt
FROM suppliers;

/* 9. Products below reorder point */
SELECT product_id, warehouse_id, current_stock,
       ROUND(avg_daily_demand,4) avg_daily_demand,
       ROUND(safety_stock,4) safety_stock, ROUND(reorder_point,4) reorder_point
FROM v_inventory_reorder
WHERE avg_daily_demand > 0 AND current_stock <= reorder_point
ORDER BY (reorder_point - current_stock) DESC;

/* 10. Products with zero stock */
SELECT product_id, warehouse_id, current_stock, alert_type
FROM v_inventory_reorder WHERE current_stock = 0 ORDER BY product_id, warehouse_id;

/* 11. Products requiring replenishment (locked alert rule) */
SELECT product_id, warehouse_id, alert_type, current_stock, ROUND(reorder_point,4) reorder_point
FROM v_inventory_reorder WHERE needs_replenishment = 1 ORDER BY alert_type, product_id;

/* 12. Highest and lowest demand products */
SELECT * FROM (
    SELECT product_id, SUM(units_sold) total_units_sold
    FROM sales GROUP BY product_id ORDER BY total_units_sold DESC)
WHERE ROWNUM <= 5;
SELECT * FROM (
    SELECT product_id, SUM(units_sold) total_units_sold
    FROM sales GROUP BY product_id ORDER BY total_units_sold ASC)
WHERE ROWNUM <= 5;

/* ---- stock-out specifics ---- */
/* zero-sales days kept in demand stats; NO_DEMAND rows (ADD=0) listed separately */
SELECT COUNT(*) zero_sales_transactions FROM sales WHERE units_sold = 0;
SELECT product_id, warehouse_id FROM v_inventory_reorder WHERE alert_type = 'NO_DEMAND';
/* fewer than two demand observations (sample sigma cannot be computed) */
SELECT product_id, warehouse_id, demand_observations
FROM v_inventory_reorder WHERE sigma_status = 'INSUFFICIENT_DATA';
/* stock cover */
SELECT product_id, warehouse_id, current_stock, ROUND(avg_daily_demand,4) avg_daily_demand,
       ROUND(stock_cover_days,4) stock_cover_days
FROM v_inventory_reorder ORDER BY stock_cover_days NULLS LAST;

/* ---- alert breakdown ---- */
SELECT alert_type, COUNT(*) AS cnt FROM v_inventory_reorder GROUP BY alert_type ORDER BY cnt DESC;

/* ---- ROP / SS explicitly, unrounded + 4-dp display (formula parity) ---- */
SELECT product_id, warehouse_id,
       avg_daily_demand, sigma_d, lead_time_days, safety_stock, reorder_point,
       ROUND(avg_daily_demand,4) disp_add, ROUND(safety_stock,4) disp_ss, ROUND(reorder_point,4) disp_rop
FROM v_inventory_reorder ORDER BY product_id, warehouse_id;

/* ---- manual reorder-point verification sample (first 10 rows; compare with
      docs/rop_manual_verification_10_skus.md and a hand calculation) ---- */
SELECT * FROM (
    SELECT product_id, warehouse_id, total_units_sold, observed_days,
           avg_daily_demand, sigma_d, lead_time_days, safety_stock, reorder_point
    FROM v_inventory_reorder ORDER BY product_id, warehouse_id)
WHERE ROWNUM <= 10;

/* ---- purchase orders ---- */
SELECT po_status, COUNT(*) FROM purchase_orders GROUP BY po_status;
SELECT supplier_id, COUNT(*) pos, SUM(ordered_qty) ordered, SUM(received_qty) received
FROM purchase_orders GROUP BY supplier_id;

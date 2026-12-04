/* ============================================================================
   P9 - Oracle views (07_create_views.sql)  [numbered 07 per project checklist]
   Run AFTER data load. These views are the source for:
     - SQL analysis (06_analysis_queries.sql)
     - PL/SQL stock alerts (08_stock_alert_procedure.sql)
     - Power BI: cleaned CSV exports from these views, IMPORT MODE.
       (locked snapshot/import workflow - NOT a live Oracle connection
        no gateway. Column names match the Python mirror exports.)
   -------------------------------------------------------------------------
   FORMULAS (locked identical in Python src/inventory_calc.py + Power BI DAX):
     ADD (avg_daily_demand) = total_units_sold / observed_days
       observed days = days with a sales record ZERO-SALES DAYS INCLUDED
       NO_DEMAND when ADD = 0.
     sigma_D = SAMPLE stddev of daily units sold (STDDEV_SAMP ddof=1)
       zero-sales days included N < 2 -> NULL + sigma_status='INSUFFICIENT_DATA'
       sigma treated as 0 downstream.
     SS  = 1.65 * sigma_D * SQRT(LT)  LT = supplier.lead_time_days (days)
       fixed-LT assumption lead-time VARIABILITY NOT modelled inside SS
       invalid/missing LT -> SS=0 stored UNROUNDED round only for display.
     ROP = ADD * LT + SS
     stock_cover_days = current_stock / ADD  ADD=0 -> NULL (NO_DEMAND)
   ALERT PRECEDENCE (exact labels):
     ADD=0 -> NO_DEMAND  ADD>0 AND current_stock=0 -> CRITICAL_ZERO_STOCK 
     ADD>0 AND current_stock <= ROP -> WARNING_BELOW_ROP  else HEALTHY.
   NOTE: Oracle reserved word ADD -> column avg_daily_demand.
   NOT EXECUTED in this environment verify in Oracle SQL Developer.
   ============================================================================ */

/* daily demand per product x warehouse explicit units_sold=0 rows KEPT (0) days with NO sales record are not counted as observed observed_days = days with a record */
CREATE OR REPLACE VIEW v_daily_demand AS
SELECT s.product_id, s.warehouse_id, s.sale_date, SUM(s.units_sold) AS units_sold
FROM sales s
GROUP BY s.product_id, s.warehouse_id, s.sale_date;

/* core reorder-point + alert view GRAIN product_id x warehouse_id */
CREATE OR REPLACE VIEW v_inventory_reorder AS
WITH demand AS (
    SELECT d.product_id, d.warehouse_id,
           SUM(d.units_sold)            AS total_units_sold,
           COUNT(*)                     AS observed_days,
           COUNT(*)                     AS demand_observations,
           STDDEV_SAMP(d.units_sold)    AS sigma_d,
           SUM(d.units_sold) / COUNT(*) AS avg_daily_demand
    FROM v_daily_demand d
    GROUP BY d.product_id, d.warehouse_id
),
core AS (
    SELECT i.product_id, i.warehouse_id, i.supplier_id, i.snapshot_date,
           i.current_stock, i.on_order_qty,
           s.lead_time_days,
           NVL(d.total_units_sold, 0)   AS total_units_sold,
           NVL(d.observed_days, 0)      AS observed_days,
           NVL(d.demand_observations,0) AS demand_observations,
           NVL(d.avg_daily_demand, 0)   AS avg_daily_demand,
           d.sigma_d
    FROM inventory i
    LEFT JOIN suppliers s ON s.supplier_id = i.supplier_id
    LEFT JOIN demand d     ON d.product_id = i.product_id AND d.warehouse_id = i.warehouse_id
),
calc AS (
    SELECT core.*,
           CASE WHEN NVL(demand_observations,0) >= 2 THEN 'OK' ELSE 'INSUFFICIENT_DATA' END AS sigma_status,
           CASE WHEN lead_time_days IS NOT NULL AND lead_time_days > 0
                THEN 1.65 * NVL(sigma_d,0) * SQRT(lead_time_days)
                ELSE 0 END AS safety_stock,
           CASE WHEN lead_time_days IS NOT NULL AND lead_time_days > 0 THEN 1 ELSE 0 END AS lt_ok
    FROM core
),
rop AS (
    SELECT calc.*,
           CASE WHEN lt_ok = 1 THEN avg_daily_demand * lead_time_days + safety_stock END AS reorder_point,
           CASE WHEN avg_daily_demand = 0 THEN NULL
                ELSE current_stock / avg_daily_demand END AS stock_cover_days
    FROM calc
)
SELECT rop.product_id, rop.warehouse_id, rop.supplier_id, rop.snapshot_date,
       rop.current_stock, rop.on_order_qty, rop.lead_time_days,
       rop.total_units_sold, rop.observed_days, rop.demand_observations,
       rop.avg_daily_demand, rop.sigma_d, rop.sigma_status,
       rop.safety_stock, rop.reorder_point, rop.stock_cover_days,
       GREATEST(0, CEIL(NVL(rop.reorder_point,0) + rop.avg_daily_demand*7 - (rop.current_stock + NVL(rop.on_order_qty,0)))) AS recommended_order_qty,
       CASE
           WHEN rop.avg_daily_demand = 0 THEN 'NO_DEMAND'
           WHEN rop.current_stock = 0 THEN 'CRITICAL_ZERO_STOCK'
           WHEN rop.reorder_point IS NOT NULL AND rop.current_stock <= rop.reorder_point THEN 'WARNING_BELOW_ROP'
           ELSE 'HEALTHY'
       END AS alert_type,
       CASE
           WHEN rop.avg_daily_demand = 0 THEN 0
           WHEN rop.current_stock = 0 THEN 1
           WHEN rop.reorder_point IS NOT NULL AND rop.current_stock <= rop.reorder_point THEN 1
           ELSE 0
       END AS needs_replenishment
FROM rop;

/* flat stock-alert view (Power BI) */
CREATE OR REPLACE VIEW v_stock_alerts AS
SELECT product_id, warehouse_id, alert_type, current_stock,
       avg_daily_demand, reorder_point, needs_replenishment, recommended_order_qty
FROM v_inventory_reorder;

/* ---------------- simple Power BI views ---------------- */
CREATE OR REPLACE VIEW v_products AS SELECT product_id, data_source, is_synthetic FROM products;
CREATE OR REPLACE VIEW v_warehouses AS SELECT * FROM warehouses;
CREATE OR REPLACE VIEW v_suppliers AS SELECT * FROM suppliers;
CREATE OR REPLACE VIEW v_inventory AS SELECT * FROM inventory;
CREATE OR REPLACE VIEW v_purchase_orders AS SELECT * FROM purchase_orders;
CREATE OR REPLACE VIEW v_dim_date AS SELECT * FROM dim_date;

CREATE OR REPLACE VIEW v_sales AS
SELECT sale_id, sale_date, store_id, product_id, category, region, warehouse_id,
       inventory_level, units_sold, units_ordered, demand_forecast, price, discount,
       weather_condition, holiday_promotion, competitor_pricing, seasonality,
       data_source, is_synthetic, warehouse_is_synthetic
FROM sales;

CREATE OR REPLACE VIEW v_monthly_sales AS
SELECT TO_CHAR(sale_date,'YYYY-MM') AS year_month, SUM(units_sold) AS units_sold
FROM sales GROUP BY TO_CHAR(sale_date,'YYYY-MM');

CREATE OR REPLACE VIEW v_product_sales AS
SELECT product_id, SUM(units_sold) AS total_units_sold FROM sales GROUP BY product_id;

CREATE OR REPLACE VIEW v_category_sales AS
SELECT category, SUM(units_sold) AS total_units_sold FROM sales GROUP BY category;

CREATE OR REPLACE VIEW v_supplier_lead_times AS
SELECT supplier_id, supplier_name, lead_time_days, lead_time_days_flag, is_synthetic FROM suppliers;

/* per-product aggregate (for product-level KPIs) */
CREATE OR REPLACE VIEW v_product_summary AS
SELECT v.product_id,
       SUM(v.current_stock) AS total_current_stock,
       SUM(v.total_units_sold) AS total_units_sold,
       COUNT(DISTINCT v.warehouse_id) AS warehouses,
       SUM(v.total_units_sold) / NULLIF(SUM(v.observed_days),0) AS avg_daily_demand,
       p.data_source, p.is_synthetic
FROM v_inventory_reorder v
LEFT JOIN products p ON p.product_id = v.product_id
GROUP BY v.product_id, p.data_source, p.is_synthetic;

/* generated stock-alert table for Power BI */
CREATE OR REPLACE VIEW v_stock_alerts_table AS SELECT * FROM stock_alerts;

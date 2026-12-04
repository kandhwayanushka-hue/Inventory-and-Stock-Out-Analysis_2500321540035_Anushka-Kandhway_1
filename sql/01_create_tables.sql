
/* ============================================================================
   P7/P8 - Oracle DDL (01_create_tables.sql)
   Inventory and Stock-Out Analysis - Oracle SQL/PLSQL. NOT SQLite / NOT MySQL.
   Run order: 01_create_tables.sql -> 02_create_constraints.sql ->
              03_create_sequences.sql -> 04_load_data.sql -> 05_verify_data.sql
   NOT EXECUTED in this environment (no Oracle server). Provide expected-results
   notes in comments verify in Oracle SQL Developer before marking P8 complete.
   Naming: lower_snake_case Oracle folds unquoted identifiers to upper - fine.
   ADD is an Oracle reserved word -> column is named avg_daily_demand.
   ============================================================================ */

/* ---------- optional re-run helper (uncomment to drop first) ----------
BEGIN
  FOR c IN (SELECT table_name FROM user_tables WHERE table_name IN
              ('ALERT_EXECUTION_LOG','STOCK_ALERTS','PURCHASE_ORDERS','INVENTORY','SALES','SUPPLIERS',
               'WAREHOUSES','PRODUCTS','DIM_DATE')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE '||c.table_name||' CASCADE CONSTRAINTS'
  END LOOP
END
/
*/

/* ---------------- DIM_DATE (date dimension included: sales are date-driven) ---------------- */
CREATE TABLE dim_date (
    date_id          NUMBER(8)    NOT NULL,          -- YYYYMMDD
    full_date        DATE         NOT NULL,
    day              NUMBER(2)    NOT NULL,
    day_name         VARCHAR2(15) NOT NULL,
    day_of_week      NUMBER(1)    NOT NULL,          -- 1=Monday .. 7=Sunday
    is_weekend       NUMBER(1)    NOT NULL,
    week_of_year     NUMBER(2)    NOT NULL,
    month            NUMBER(2)    NOT NULL,
    month_name       VARCHAR2(15) NOT NULL,
    month_start_date DATE         NOT NULL,
    quarter          NUMBER(1)    NOT NULL,
    year             NUMBER(4)    NOT NULL
);

/* ---------------- PRODUCTS ---------------- */
CREATE TABLE products (
    product_id   VARCHAR2(20) NOT NULL,              -- Kaggle 'Product ID' e.g. P0001
    data_source  VARCHAR2(20) NOT NULL,              -- kaggle / synthetic
    is_synthetic NUMBER(1)    NOT NULL
);
/* NOTE: source has no stable product name/category/price per product those are
   transaction-level in `sales`. Nothing invented. */

/* ---------------- WAREHOUSES (synthetic) ---------------- */
CREATE TABLE warehouses (
    warehouse_id VARCHAR2(20)  NOT NULL,             -- WH001..WH020
    store_id     VARCHAR2(20)  NOT NULL,             -- Kaggle store (synthetic assignment)
    region       VARCHAR2(30)  NOT NULL,             -- Kaggle region
    warehouse_name VARCHAR2(100),
    city         VARCHAR2(50),
    capacity_units NUMBER(10),
    data_source  VARCHAR2(20)  NOT NULL,
    is_synthetic NUMBER(1)     NOT NULL
);

/* ---------------- SUPPLIERS (synthetic) ---------------- */
CREATE TABLE suppliers (
    supplier_id      VARCHAR2(20)  NOT NULL,         -- SUP001..SUP008
    supplier_name    VARCHAR2(100) NOT NULL,
    lead_time_days   NUMBER(5)     NOT NULL,         -- LT in days fixed-LT SS assumption
    contact_email    VARCHAR2(120),
    payment_terms_days NUMBER(5),
    supplier_rating  NUMBER(3,2),
    data_source      VARCHAR2(20)  NOT NULL,
    is_synthetic     NUMBER(1)     NOT NULL,
    lead_time_days_flag VARCHAR2(20) DEFAULT 'OK' NOT NULL  -- OK / INVALID
);

/* ---------------- SALES (Kaggle + synthetic warehouse mapping) ---------------- */
CREATE TABLE sales (
    sale_id        VARCHAR2(20)  NOT NULL,           -- surrogate (documented added at integration)
    sale_date      DATE          NOT NULL,
    store_id       VARCHAR2(20)  NOT NULL,
    product_id     VARCHAR2(20)  NOT NULL,           -- FK products
    category       VARCHAR2(30)  NOT NULL,           -- transaction-level (varies per row in source!)
    region         VARCHAR2(30)  NOT NULL,
    warehouse_id   VARCHAR2(20)  NOT NULL,           -- FK warehouses (synthetic assignment)
    inventory_level NUMBER(12),
    units_sold     NUMBER(10)    NOT NULL,           -- 0 allowed (zero-sales day) <0 invalid
    units_ordered  NUMBER(10),
    demand_forecast NUMBER(12,4),
    price          NUMBER(12,4),
    discount       NUMBER(12,4),
    weather_condition VARCHAR2(30),
    holiday_promotion NUMBER(1),
    competitor_pricing NUMBER(12,4),
    seasonality    VARCHAR2(20),
    data_source    VARCHAR2(20)  NOT NULL,           -- kaggle
    is_synthetic   NUMBER(1)     NOT NULL,           -- sales data itself: 0
    warehouse_is_synthetic NUMBER(1) NOT NULL        -- warehouse attr synthetic: 1
);

/* ---------------- INVENTORY (synthetic snapshot grain product x warehouse) ---------------- */
CREATE TABLE inventory (
    inventory_id   VARCHAR2(20) NOT NULL,
    product_id     VARCHAR2(20) NOT NULL,            -- FK products
    warehouse_id   VARCHAR2(20) NOT NULL,            -- FK warehouses
    supplier_id    VARCHAR2(20) NOT NULL,            -- FK suppliers
    snapshot_date  DATE         NOT NULL,
    current_stock  NUMBER(12)   NOT NULL,            -- 0 allowed <0 invalid (quarantined + CHECK)
    on_order_qty   NUMBER(12)   DEFAULT 0 NOT NULL,
    safety_stock   NUMBER(12,4),                     -- raw synthetic source value INFORMATIONAL ONLY
                                                     -- computed SS is recomputed in v_inventory_reorder
    min_stock      NUMBER(12),
    max_stock      NUMBER(12),
    last_replenished_date DATE,
    data_source    VARCHAR2(20) NOT NULL,
    is_synthetic   NUMBER(1)    NOT NULL,
    safety_stock_source_flag VARCHAR2(30) DEFAULT 'OK' NOT NULL  -- OK / MISSING_SOURCE_VALUE
);

/* ---------------- PURCHASE ORDERS (synthetic) ---------------- */
CREATE TABLE purchase_orders (
    po_id          VARCHAR2(20) NOT NULL,
    po_number      VARCHAR2(40) NOT NULL,            -- UNIQUE
    product_id     VARCHAR2(20) NOT NULL,            -- FK products
    warehouse_id   VARCHAR2(20) NOT NULL,            -- FK warehouses
    supplier_id    VARCHAR2(20) NOT NULL,            -- FK suppliers
    order_date     DATE         NOT NULL,
    expected_receipt_date DATE,
    receipt_date   DATE,                             -- NULL if not yet received must be >= order_date
    ordered_qty    NUMBER(12)   NOT NULL,            -- > 0
    received_qty   NUMBER(12)   DEFAULT 0 NOT NULL,  -- >= 0 and <= ordered_qty
    po_status      VARCHAR2(30) NOT NULL,            -- ORDERED/PARTIALLY_RECEIVED/RECEIVED/CANCELLED
    data_source    VARCHAR2(20) NOT NULL,
    is_synthetic   NUMBER(1)    NOT NULL
);

/* ---------------- STOCK_ALERTS (output of PL/SQL sp_generate_stock_alerts) ---------------- */
CREATE TABLE stock_alerts (
    alert_id       NUMBER        NOT NULL,
    run_id         VARCHAR2(50)  NOT NULL,
    product_id     VARCHAR2(20)  NOT NULL,
    warehouse_id   VARCHAR2(20)  NOT NULL,
    supplier_id    VARCHAR2(20),
    alert_type     VARCHAR2(30)  NOT NULL,           -- exact locked labels
    current_stock  NUMBER(12),
    avg_daily_demand NUMBER(18,4),
    sigma_d        NUMBER(18,4),
    sigma_status   VARCHAR2(30),
    safety_stock   NUMBER(18,4),
    reorder_point  NUMBER(18,4),
    stock_cover_days NUMBER(18,4),
    lead_time_days NUMBER(5),
    needs_replenishment NUMBER(1),
    recommended_order_qty NUMBER(12,0),
    generated_at   DATE          NOT NULL,
    generated_by   VARCHAR2(50)
);

/* ---------------- ALERT_EXECUTION_LOG (SRS FR15 PL/SQL batch audit) ---------------- */
CREATE TABLE alert_execution_log (
    log_id           NUMBER        NOT NULL,
    run_id           VARCHAR2(50),
    run_timestamp    DATE          DEFAULT SYSDATE NOT NULL,
    target_snapshot_date DATE,
    rows_processed   NUMBER(10,0),
    alerts_upserted  NUMBER(10,0),
    execution_status VARCHAR2(20)  NOT NULL,        -- SUCCESS / FAILED
    error_code       VARCHAR2(20),
    error_message    VARCHAR2(4000)
);

/* ============================================================================
   P8 - Oracle constraints (02_create_constraints.sql)
   Run AFTER 01_create_tables.sql and data load order considerations.
   Primary keys, foreign keys, NOT NULL, UNIQUE, CHECK. NOT EXECUTED here.
   ============================================================================ */

/* ---------- PRIMARY KEYS ---------- */
ALTER TABLE dim_date        ADD CONSTRAINT pk_dim_date        PRIMARY KEY (date_id);
ALTER TABLE products        ADD CONSTRAINT pk_products        PRIMARY KEY (product_id);
ALTER TABLE warehouses      ADD CONSTRAINT pk_warehouses      PRIMARY KEY (warehouse_id);
ALTER TABLE suppliers       ADD CONSTRAINT pk_suppliers       PRIMARY KEY (supplier_id);
ALTER TABLE sales           ADD CONSTRAINT pk_sales           PRIMARY KEY (sale_id);
ALTER TABLE inventory       ADD CONSTRAINT pk_inventory       PRIMARY KEY (inventory_id);
ALTER TABLE purchase_orders ADD CONSTRAINT pk_purchase_orders PRIMARY KEY (po_id);
ALTER TABLE stock_alerts    ADD CONSTRAINT pk_stock_alerts    PRIMARY KEY (alert_id);

/* ---------- UNIQUE ---------- */
ALTER TABLE dim_date        ADD CONSTRAINT uq_dim_date_full_date   UNIQUE (full_date);
ALTER TABLE purchase_orders ADD CONSTRAINT uq_po_number            UNIQUE (po_number);
ALTER TABLE sales           ADD CONSTRAINT uq_sales_natural        UNIQUE (sale_date, store_id, product_id, warehouse_id);
ALTER TABLE inventory       ADD CONSTRAINT uq_inventory_grain      UNIQUE (product_id, warehouse_id, snapshot_date);

/* ---------- FOREIGN KEYS (parents before children on load) ---------- */
ALTER TABLE sales           ADD CONSTRAINT fk_sales_product    FOREIGN KEY (product_id)   REFERENCES products(product_id);
ALTER TABLE sales           ADD CONSTRAINT fk_sales_warehouse  FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id);

ALTER TABLE inventory       ADD CONSTRAINT fk_inv_product      FOREIGN KEY (product_id)   REFERENCES products(product_id);
ALTER TABLE inventory       ADD CONSTRAINT fk_inv_warehouse    FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id);
ALTER TABLE inventory       ADD CONSTRAINT fk_inv_supplier     FOREIGN KEY (supplier_id)  REFERENCES suppliers(supplier_id);

ALTER TABLE purchase_orders ADD CONSTRAINT fk_po_product       FOREIGN KEY (product_id)   REFERENCES products(product_id);
ALTER TABLE purchase_orders ADD CONSTRAINT fk_po_warehouse     FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id);
ALTER TABLE purchase_orders ADD CONSTRAINT fk_po_supplier      FOREIGN KEY (supplier_id)  REFERENCES suppliers(supplier_id);

ALTER TABLE stock_alerts    ADD CONSTRAINT fk_alert_product    FOREIGN KEY (product_id)   REFERENCES products(product_id);
ALTER TABLE stock_alerts    ADD CONSTRAINT fk_alert_warehouse  FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id);
ALTER TABLE stock_alerts    ADD CONSTRAINT fk_alert_supplier   FOREIGN KEY (supplier_id)  REFERENCES suppliers(supplier_id);

/* ---------- CHECK constraints (business validity mirrors P6 cleaning) ---------- */
ALTER TABLE products   ADD CONSTRAINT ck_products_synth        CHECK (is_synthetic IN (0,1));
ALTER TABLE warehouses ADD CONSTRAINT ck_wh_synth              CHECK (is_synthetic IN (0,1));
ALTER TABLE suppliers  ADD CONSTRAINT ck_suppliers_synth       CHECK (is_synthetic IN (0,1));
ALTER TABLE suppliers  ADD CONSTRAINT ck_suppliers_leadtime    CHECK (lead_time_days > 0);
ALTER TABLE suppliers  ADD CONSTRAINT ck_suppliers_rating      CHECK (supplier_rating IS NULL OR supplier_rating BETWEEN 0 AND 5);
ALTER TABLE suppliers  ADD CONSTRAINT ck_suppliers_lt_flag     CHECK (lead_time_days_flag IN ('OK','INVALID'));

ALTER TABLE sales      ADD CONSTRAINT ck_sales_units_sold      CHECK (units_sold >= 0);
ALTER TABLE sales      ADD CONSTRAINT ck_sales_units_ordered   CHECK (units_ordered IS NULL OR units_ordered >= 0);
ALTER TABLE sales      ADD CONSTRAINT ck_sales_holiday         CHECK (holiday_promotion IS NULL OR holiday_promotion IN (0,1));
ALTER TABLE sales      ADD CONSTRAINT ck_sales_synth           CHECK (is_synthetic IN (0,1));
ALTER TABLE sales      ADD CONSTRAINT ck_sales_wh_synth        CHECK (warehouse_is_synthetic IN (0,1));

ALTER TABLE inventory  ADD CONSTRAINT ck_inv_current_stock     CHECK (current_stock >= 0);
ALTER TABLE inventory  ADD CONSTRAINT ck_inv_on_order          CHECK (on_order_qty >= 0);
ALTER TABLE inventory  ADD CONSTRAINT ck_inv_minmax            CHECK (min_stock IS NULL OR max_stock IS NULL OR max_stock >= min_stock);
ALTER TABLE inventory  ADD CONSTRAINT ck_inv_synth             CHECK (is_synthetic IN (0,1));

ALTER TABLE purchase_orders ADD CONSTRAINT ck_po_ordered_qty   CHECK (ordered_qty > 0);
ALTER TABLE purchase_orders ADD CONSTRAINT ck_po_received_qty  CHECK (received_qty >= 0 AND received_qty <= ordered_qty);
ALTER TABLE purchase_orders ADD CONSTRAINT ck_po_dates         CHECK (receipt_date IS NULL OR order_date IS NULL OR receipt_date >= order_date);
ALTER TABLE purchase_orders ADD CONSTRAINT ck_po_status        CHECK (po_status IN ('ORDERED','PARTIALLY_RECEIVED','RECEIVED','CANCELLED'));
ALTER TABLE purchase_orders ADD CONSTRAINT ck_po_synth         CHECK (is_synthetic IN (0,1));

ALTER TABLE stock_alerts ADD CONSTRAINT ck_alert_type          CHECK (alert_type IN ('NO_DEMAND','CRITICAL_ZERO_STOCK','WARNING_BELOW_ROP','HEALTHY'));
ALTER TABLE stock_alerts ADD CONSTRAINT ck_alert_needs_replen  CHECK (needs_replenishment IN (0,1));

ALTER TABLE dim_date ADD CONSTRAINT ck_dim_weekend CHECK (is_weekend IN (0,1));
ALTER TABLE dim_date ADD CONSTRAINT ck_dim_quarter CHECK (quarter BETWEEN 1 AND 4);

ALTER TABLE alert_execution_log ADD CONSTRAINT pk_alert_exec_log PRIMARY KEY (log_id);
ALTER TABLE alert_execution_log ADD CONSTRAINT ck_alert_exec_status CHECK (execution_status IN ('SUCCESS','FAILED'));

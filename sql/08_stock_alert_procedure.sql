/* ============================================================================
   P9 - PL/SQL stock-alert procedure (08_stock_alert_procedure.sql)
   Reads v_inventory_reorder, applies the LOCKED alert precedence, populates
   stock_alerts. Idempotent per run_id. Exception handling + rollback.
   Run AFTER 07_create_views.sql. NOT EXECUTED in this environment.
   Exec:  EXEC sp_generate_stock_alerts;            -- new run id = SYSDATE
          EXEC sp_generate_stock_alerts('MY_RUN');  -- explicit run id
   ============================================================================ */

CREATE OR REPLACE PROCEDURE sp_generate_stock_alerts (
    p_run_id IN VARCHAR2 DEFAULT NULL
)
IS
    l_run_id   VARCHAR2(50);
    l_inserted NUMBER := 0;
    l_counts   VARCHAR2(4000);
BEGIN
    l_run_id := NVL(p_run_id, 'RUN_' || TO_CHAR(SYSDATE, 'YYYYMMDDHH24MISS'));

    /* idempotent: clear only THIS run id */
    DELETE FROM stock_alerts WHERE run_id = l_run_id;

    INSERT INTO stock_alerts (
        alert_id, run_id, product_id, warehouse_id, supplier_id, alert_type,
        current_stock, avg_daily_demand, sigma_d, sigma_status,
        safety_stock, reorder_point, stock_cover_days, lead_time_days,
        needs_replenishment, generated_at, generated_by
    )
    SELECT seq_alert_id.NEXTVAL,
           l_run_id,
           v.product_id, v.warehouse_id, v.supplier_id,
           /* locked precedence */
           CASE
               WHEN v.avg_daily_demand = 0 THEN 'NO_DEMAND'
               WHEN v.current_stock = 0 THEN 'CRITICAL_ZERO_STOCK'
               WHEN v.reorder_point IS NOT NULL AND v.current_stock <= v.reorder_point THEN 'WARNING_BELOW_ROP'
               ELSE 'HEALTHY'
           END AS alert_type,
           v.current_stock, v.avg_daily_demand, v.sigma_d, v.sigma_status,
           v.safety_stock, v.reorder_point, v.stock_cover_days, v.lead_time_days,
           CASE
               WHEN v.avg_daily_demand = 0 THEN 0
               WHEN v.current_stock = 0 THEN 1
               WHEN v.reorder_point IS NOT NULL AND v.current_stock <= v.reorder_point THEN 1
               ELSE 0
           END AS needs_replenishment,
           SYSDATE, USER
    FROM v_inventory_reorder v;

    l_inserted := SQL%ROWCOUNT;
    COMMIT;

    SELECT LISTAGG(alert_type || '=' || cnt, ', ') WITHIN GROUP (ORDER BY alert_type)
    INTO l_counts
    FROM (SELECT alert_type, COUNT(*) cnt FROM stock_alerts WHERE run_id = l_run_id GROUP BY alert_type);

    DBMS_OUTPUT.PUT_LINE('sp_generate_stock_alerts run_id=' || l_run_id ||
                         ' inserted=' || l_inserted || ' [' || NVL(l_counts,'none') || ']');
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        DBMS_OUTPUT.PUT_LINE('ERROR in sp_generate_stock_alerts: ' || SQLERRM);
        RAISE_APPLICATION_ERROR(-20001, 'sp_generate_stock_alerts failed: ' || SQLERRM);
END sp_generate_stock_alerts;
/

/* grants (adjust to your Power BI read user):
GRANT SELECT ON v_inventory_reorder TO pbi_read;
GRANT SELECT ON v_stock_alerts TO pbi_read;
GRANT SELECT ON stock_alerts TO pbi_read;
*/

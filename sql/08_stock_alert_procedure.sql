/* ============================================================================
   P9 - PL/SQL stock-alert procedure (08_stock_alert_procedure.sql)
   Reads v_inventory_reorder, applies the LOCKED alert precedence, populates
   stock_alerts. Idempotent per run_id. Exception handling + rollback.
   Adds SRS-v2 `recommended_order_qty` (BR09) + `alert_execution_log` (FR15).
   Run AFTER 07_create_views.sql. NOT executed in this environment (verified on
   a disposable Oracle 21c XE test container re-run in your Oracle).
   Exec:  EXEC sp_generate_stock_alerts            -- new run id = SYSDATE
          EXEC sp_generate_stock_alerts('MY_RUN')  -- explicit run id
   ============================================================================ */

CREATE OR REPLACE PROCEDURE sp_generate_stock_alerts (
    p_run_id IN VARCHAR2 DEFAULT NULL
)
IS
    l_run_id   VARCHAR2(50);
    l_inserted NUMBER := 0;
    l_counts   VARCHAR2(4000);
    l_snapshot DATE;
    l_errm     VARCHAR2(4000);
    l_sqlcode  NUMBER;
BEGIN
    l_run_id := NVL(p_run_id, 'RUN_' || TO_CHAR(SYSDATE, 'YYYYMMDDHH24MISS'));
    SELECT MAX(snapshot_date) INTO l_snapshot FROM inventory;

    /* idempotent: clear only THIS run id */
    DELETE FROM stock_alerts WHERE run_id = l_run_id;

    INSERT INTO stock_alerts (
        alert_id, run_id, product_id, warehouse_id, supplier_id, alert_type,
        current_stock, avg_daily_demand, sigma_d, sigma_status,
        safety_stock, reorder_point, stock_cover_days, lead_time_days,
        needs_replenishment, recommended_order_qty, generated_at, generated_by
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
           /* SRS BR09: max(0, ceil(ROP + ADD*7 - (Current_Stock + on_order_qty))) */
           GREATEST(0, CEIL(NVL(v.reorder_point,0) + v.avg_daily_demand*7
                            - (v.current_stock + NVL(v.on_order_qty,0)))) AS recommended_order_qty,
           SYSDATE, USER
    FROM v_inventory_reorder v;

    l_inserted := SQL%ROWCOUNT;
    COMMIT;

    SELECT LISTAGG(alert_type || '=' || cnt, ', ') WITHIN GROUP (ORDER BY alert_type)
    INTO l_counts
    FROM (SELECT alert_type, COUNT(*) cnt FROM stock_alerts WHERE run_id = l_run_id GROUP BY alert_type);

    INSERT INTO alert_execution_log (log_id, run_id, target_snapshot_date, rows_processed, alerts_upserted, execution_status)
    SELECT seq_alert_log.NEXTVAL, l_run_id, l_snapshot, l_inserted, l_inserted, 'SUCCESS' FROM dual;
    COMMIT;

    DBMS_OUTPUT.PUT_LINE('sp_generate_stock_alerts run_id=' || l_run_id ||
                         ' inserted=' || l_inserted || ' [' || NVL(l_counts,'none') || ']');
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        BEGIN
          l_errm := SUBSTR(SQLERRM, 1, 3900);
          l_sqlcode := SQLCODE;
          INSERT INTO alert_execution_log (log_id, run_id, target_snapshot_date, rows_processed,
                                           alerts_upserted, execution_status, error_code, error_message)
          SELECT seq_alert_log.NEXTVAL, l_run_id, l_snapshot, l_inserted, 0, 'FAILED', TO_CHAR(l_sqlcode), l_errm FROM dual;
          COMMIT;
        EXCEPTION WHEN OTHERS THEN NULL; END;
        DBMS_OUTPUT.PUT_LINE('ERROR in sp_generate_stock_alerts: ' || SQLERRM);
        RAISE_APPLICATION_ERROR(-20001, 'sp_generate_stock_alerts failed: ' || SQLERRM);
END sp_generate_stock_alerts;
/

/* grants (adjust to your Power BI read user):
GRANT SELECT ON v_inventory_reorder TO pbi_read
GRANT SELECT ON v_stock_alerts TO pbi_read
GRANT SELECT ON stock_alerts TO pbi_read
*/

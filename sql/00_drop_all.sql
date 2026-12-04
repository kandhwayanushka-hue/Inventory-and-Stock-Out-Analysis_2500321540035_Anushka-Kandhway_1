/* ============================================================================
   00 - Safe DROP (re-runnable). Run FIRST if you are rebuilding from scratch.
   Drops views + procedure + sequence + tables ignores "does not exist".
   Children before parents CASCADE CONSTRAINTS removes FKs.
   ORA-02449/ORA-00942 etc. swallowed. NOT destructive to CSV source data.
   ============================================================================ */
SET SERVEROUTPUT ON

BEGIN
  -- views
  FOR v IN (SELECT view_name FROM user_views) LOOP
    BEGIN EXECUTE IMMEDIATE 'DROP VIEW '||v.view_name; EXCEPTION WHEN OTHERS THEN NULL; END;
  END LOOP;
  -- procedure
  BEGIN EXECUTE IMMEDIATE 'DROP PROCEDURE sp_generate_stock_alerts'; EXCEPTION WHEN OTHERS THEN NULL; END;
  -- sequence
  BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_alert_id'; EXCEPTION WHEN OTHERS THEN NULL; END;
  BEGIN EXECUTE IMMEDIATE 'DROP SEQUENCE seq_alert_log'; EXCEPTION WHEN OTHERS THEN NULL; END;
  -- tables: children first, then parents CASCADE CONSTRAINTS anyway
  FOR t IN (SELECT table_name FROM user_tables WHERE table_name IN (
              'ALERT_EXECUTION_LOG','STOCK_ALERTS','PURCHASE_ORDERS','INVENTORY','SALES','SUPPLIERS',
              'WAREHOUSES','PRODUCTS','DIM_DATE')) LOOP
    BEGIN
      EXECUTE IMMEDIATE 'DROP TABLE '||t.table_name||' CASCADE CONSTRAINTS';
      DBMS_OUTPUT.PUT_LINE('dropped '||t.table_name);
    EXCEPTION WHEN OTHERS THEN NULL; END;
  END LOOP;
END;
/

/* Clean rebuild order:
   @sql/00_drop_all.sql
   @sql/01_create_tables.sql
   @sql/02_create_constraints.sql
   @sql/03_create_sequences.sql
   @sql/04_load_data.sql        (then actually LOAD CSVs: see sql/load/ or GUI import)
   @sql/05_verify_data.sql
   @sql/07_create_views.sql
   @sql/08_stock_alert_procedure.sql
   EXEC sp_generate_stock_alerts
   @sql/06_analysis_queries.sql
*/

/* ============================================================================
   P8 - Oracle sequences (03_create_sequences.sql) - "only if required"
   sale_id is loaded from CSV (documented surrogate). We need:
     seq_alert_id : alert_id for stock_alerts rows produced by PL/SQL.
   NOT EXECUTED here.
   ============================================================================ */

CREATE SEQUENCE seq_alert_id
    START WITH 1 INCREMENT BY 1 NOCACHE NOCYCLE;

/* If you prefer DB-generated sale ids instead of the CSV surrogate:
CREATE SEQUENCE seq_sale_id START WITH 1 INCREMENT BY 1 NOCACHE NOCYCLE
-- then load sales without sale_id and use seq_sale_id.NEXTVAL in the INSERT.
*/

CREATE SEQUENCE seq_alert_log START WITH 1 INCREMENT BY 1 NOCACHE NOCYCLE;

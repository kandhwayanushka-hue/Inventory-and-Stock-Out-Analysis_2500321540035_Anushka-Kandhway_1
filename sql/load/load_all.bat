@echo off
REM Run from PROJECT ROOT. sqlldr on PATH. Set ORACLE_USER/PASSWORD/TNS in env; do NOT hardcode.
REM Order: parents before children. Tables must exist (01+02) and be empty (or APPEND to already-loaded).
set NLS_DATE_FORMAT=YYYY-MM-DD
set NLS_LANG=AMERICAN_AMERICA.AL32UTF8
set CONN=%ORACLE_USER%/%ORACLE_PASSWORD%@%ORACLE_TNS%
sqlldr userid=%CONN% control=sql\load\dim_date.ctl        log=sql\load\dim_date.log        bad=sql\load\dim_date.bad
sqlldr userid=%CONN% control=sql\load\products.ctl        log=sql\load\products.log        bad=sql\load\products.bad
sqlldr userid=%CONN% control=sql\load\warehouses.ctl      log=sql\load\warehouses.log      bad=sql\load\warehouses.bad
sqlldr userid=%CONN% control=sql\load\suppliers.ctl       log=sql\load\suppliers.log       bad=sql\load\suppliers.bad
sqlldr userid=%CONN% control=sql\load\sales.ctl           log=sql\load\sales.log           bad=sql\load\sales.bad
sqlldr userid=%CONN% control=sql\load\inventory.ctl       log=sql\load\inventory.log       bad=sql\load\inventory.bad
sqlldr userid=%CONN% control=sql\load\purchase_orders.ctl log=sql\load\purchase_orders.log bad=sql\load\purchase_orders.bad
REM Check logs + .bad files; no claim of success here. Then @sql\05_verify_data.sql

@echo off
REM Run from PROJECT ROOT. sqlldr on PATH. Credentials via env; NOT hardcoded.
REM Order: parents before children. NLS set. skip=1 skips CSV header.
set NLS_DATE_FORMAT=YYYY-MM-DD
set NLS_LANG=AMERICAN_AMERICA.AL32UTF8
set CONN=%ORACLE_USER%/%ORACLE_PASSWORD%@%ORACLE_TNS%
sqlldr userid=%CONN% control=sql\load\dim_date.ctl        skip=1 log=sql\load\dim_date.log        bad=sql\load\dim_date.bad
sqlldr userid=%CONN% control=sql\load\products.ctl        skip=1 log=sql\load\products.log        bad=sql\load\products.bad
sqlldr userid=%CONN% control=sql\load\warehouses.ctl      skip=1 log=sql\load\warehouses.log      bad=sql\load\warehouses.bad
sqlldr userid=%CONN% control=sql\load\suppliers.ctl       skip=1 log=sql\load\suppliers.log       bad=sql\load\suppliers.bad
sqlldr userid=%CONN% control=sql\load\sales.ctl           skip=1 log=sql\load\sales.log           bad=sql\load\sales.bad
sqlldr userid=%CONN% control=sql\load\inventory.ctl       skip=1 log=sql\load\inventory.log       bad=sql\load\inventory.bad
sqlldr userid=%CONN% control=sql\load\purchase_orders.ctl skip=1 log=sql\load\purchase_orders.log bad=sql\load\purchase_orders.bad
REM Check logs + .bad; no claim of success. Then @sql\05_verify_data.sql

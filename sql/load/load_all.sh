#!/usr/bin/env sh
# Run from PROJECT ROOT. sqlldr on PATH. Credentials via env; NOT hardcoded.
# Order: parents before children. NLS set. skip=1 skips CSV header.
export NLS_DATE_FORMAT=YYYY-MM-DD
export NLS_LANG=AMERICAN_AMERICA.AL32UTF8
CONN="${ORACLE_USER}/${ORACLE_PASSWORD}@${ORACLE_TNS}"
for t in dim_date products warehouses suppliers sales inventory purchase_orders; do
  sqlldr "userid=$CONN" control="sql/load/$t.ctl" skip=1 log="sql/load/$t.log" bad="sql/load/$t.bad"
done
# Check logs + .bad; no claim of success. Then @sql/05_verify_data.sql

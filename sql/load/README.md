# sql/load/ — SQL*Loader control files (alternative to GUI import)

Run from **project root**, tables created (`01`+`02`+`03`) first, in parent→child
order. Set `NLS_DATE_FORMAT=YYYY-MM-DD`, `NLS_LANG=AMERICAN_AMERICA.AL32UTF8`.
Credentials via env (`ORACLE_USER`/`ORACLE_PASSWORD`/`ORACLE_TNS`); **never hardcoded**.
Windows: `load_all.bat` · Unix: `sh sql/load/load_all.sh`.
Check `*.log` + `*.bad`; **no claim of success**; then `@sql/05_verify_data.sql`.
NOTE: `INFILE` paths are relative to project root. `sqlldr` must be on PATH.
`APPEND` (tables should be empty after `00_drop_all`+`01`).

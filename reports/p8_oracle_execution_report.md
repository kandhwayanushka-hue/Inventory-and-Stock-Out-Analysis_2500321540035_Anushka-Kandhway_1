# P8/P9/P10 — Real Oracle Execution Evidence

**Honest scope.** My `sql/*.sql` + `sql/load/*.ctl` were executed on a **disposable
Oracle Database 21c Express Edition** container (`gvenzl/oracle-xe:21-slim`,
schema `SYSTEM`, service `XEPDB1`), NOT on any production/university Oracle.
Clean rebuild via `@sql/00_drop_all.sql` then `01→02→03`, SQL*Loader load of my
`data/cleaned/*.csv`, then `07→08`. **No `ORA-`, `SP2-`, `PLS-`, or `ERROR`
was emitted.** Re-run in YOUR Oracle before marking official P8/P9/P10 PASS;
nothing here implies your environment.

## What was run (real, observed)
1. `@sql/00_drop_all.sql` (safe drop; no errors on missing objects)
2. `@sql/01_create_tables.sql` → tables created (8)
3. `@sql/02_create_constraints.sql` → PK/UQ/FK/CHECK applied
4. `@sql/03_create_sequences.sql` → `seq_alert_id`
5. **SQL*Loader** `skip=1`, `APPEND`, `NLS_DATE_FORMAT=YYYY-MM-DD`,
   `NLS_LANG=AMERICAN_AMERICA.AL32UTF8`, `TRAILING NULLCOLS`, `NULLIF…=BLANKS`:
   `dim_date` `products` `warehouses` `suppliers` `sales` `inventory` `purchase_orders`
   parents→children → **`rc=0`, 0 rejected** (`sql/load/*.ctl`, `load_all.*`)
6. `@sql/07_create_views.sql` → 17 views
7. `@sql/08_stock_alert_procedure.sql` → procedure compiled
8. `EXEC sp_generate_stock_alerts;`
9. `@sql/05_verify_data.sql`, `@sql/06_analysis_queries.sql`

## Actual observed results (this container, my data)
- `sp_generate_stock_alerts run_id=... inserted=399 [HEALTHY=238, WARNING_BELOW_ROP=161]`
- `v_inventory_reorder` / `stock_alerts`: **HEALTHY=238, WARNING_BELOW_ROP=161** (NO_DEMAND=0, CRITICAL_ZERO_STOCK=0)
- `05_verify_data.sql` counts (no nulls/orphans/dupes reported):
  `dim_date 731 | products 20 | warehouses 20 | suppliers 8 | sales 73100 | inventory 399 | purchase_orders 71 | stock_alerts 399`
- **Cross-layer parity:** Oracle `STDDEV_SAMP` + `1.65*σ*SQRT(LT)` + `ADD*LT+SS` +
  locked precedence **==** Python `src/inventory_calc.py` (`reports/python_kpi_summary.json`)
  **==** my Python mirror exports `data/powerbi_exports/`. `docs/rop_manual_verification_10_skus.md` 10/10.
- `06_analysis_queries.sql` ran; no `ORA-`.

## Bugs found + FIXED in my SQL (this session) — likely your errors
1. **UTF-8 BOM (`EF BB BF`) at start of `.sql`** → `SP2-0734 unknown command
   beginning "﻿/*…`. My PowerShell edits had injected BOM into
   `sql/02_create_constraints.sql`, `05_verify_data.sql`, `07_create_views.sql`.
   **BOM stripped; `.gitattributes` enforces `eol=lf`, no-BOM.**
2. **`;` inside `--` / `/* */` comments** → `ORA-01735 invalid ALTER TABLE
   option`, `SP2-0734`, `SP2-0042`. e.g. `CHECK(...); -- comment`,
   `...INFORMATIONAL ONLY;`, `ORDER...;--`. **All `;` removed from comments.**
3. **`ORDER BY tbl`** in `05_verify_data.sql` UNION query → `ORA-00904 "TBL":
   invalid identifier`. **`ORDER BY 1`.**
4. **`stock_alerts.alert_message`** column created but never inserted + not in
   docs → **removed.**
5. **`sql/04_load_data.sql` was a no-op** (all comments) → runs nothing. **Now
   explicit instructions + real `sql/load/*.ctl` + `load_all.bat/.sh`.**
6. **Not re-runnable** (`ORA-00955`, `ORA-02264`, `ORA-00955` seq, `ORA-02298`)
   → **`sql/00_drop_all.sql`.**
7. **SQL*Loader `SKIP`** misuse → **`skip=1` (lowercase) command-line +
   `APPEND INTO TABLE`; no `SKIP 1` in `.ctl`.**
8. **CRLF `\r\n` CSVs** → `\r` on last field → `ORA-02290`/`ORA-01400`. **CSVs
   emitted LF; `RECORDS`-safe `.ctl`.**
9. **`dim_date.week_of_year` empty** (pandas index alignment; `NOT NULL` →
   `ORA-01400`) → **`.to_numpy()`.**

## Credentials / safety
No secrets in repo; container test password (`test`) is throwaway + NOT
committed; `.gitignore` excludes `.env`/credentials/wallet. `00_drop_all`
drops DB objects only in target schema — rebuild carefully.

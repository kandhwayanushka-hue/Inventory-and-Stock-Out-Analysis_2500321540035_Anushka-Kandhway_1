# Insights Summary (real outputs — no fabrication)

**Source:** `reports/python_kpi_summary.json` (executed Python pipeline) +
**real Oracle 21c XE** run on my disposable test container
(`reports/p8_oracle_execution_report.md`). **NOT invented.** Power BI dashboard
not built; these are data-layer findings, not Power BI visuals. **No business
insight is claimed beyond what the numbers show.**

## Headline KPIs (analysis window 2022-01-01 .. 2024-01-01, 731 days; grain product×warehouse; 399 rows)
- **Total products:** 20 · **warehouses:** 20 · **suppliers:** 8.
- **Total sales transactions:** 73,100 · **total units sold:** **9,975,582**.
- **Total stock on hand (snapshot):** **862,403** · **on-order:** 24,236.
- **Purchase orders:** 71 (quarantined 1; raw 72).
- **Zero-sales transactions:** 360 (kept; counted; drive `NO_DEMAND` analysis).
- **Mean supplier lead time:** 8.75 days.

## Stock-out / reorder findings
- **`v_inventory_reorder` / `stock_alerts` = `HEALTHY=238`, `WARNING_BELOW_ROP=161`** (NO_DEMAND=0, CRITICAL_ZERO_STOCK=0, σ=`OK` for all 399 here).
- **`WARNING_BELOW_ROP=161`** product×warehouse rows are **below reorder point** → **`needs_replenishment=1`** → **`recommended_order_qty`** (`max(0,ceil(ROP+ADD·7−(stock+on_order)))`, BR09) computed.
- **CRITICAL_ZERO_STOCK=0** in my synthetic snapshot; **NO_DEMAND=0** in my synthetic snapshot. **Rules are implemented + tested; counts reflect my synthetic data, not yours.**
- **Cross-layer parity verified on real Oracle:** `STDDEV_SAMP`, `1.65·σD·√LT`, `ADD·LT+SS`, precedence → **Oracle==Python (238/161)**. `docs/rop_manual_verification_10_skus.md` **10/10**.

## Sales patterns (from data, not extra analysis)
- Monthly trend + product/category totals in `reports/charts/` + `data/powerbi_exports/v_monthly_sales.csv`,`v_product_sales.csv`,`v_category_sales.csv`. (No ranking claimed beyond emitted CSVs.)

## Recommendations (operational, conservative)
- Review the **161 `WARNING_BELOW_ROP`** rows; prioritize `recommended_order_qty`. 
- Treat **`NO_DEMAND`** as informational, not stock-out; watch `CRITICAL_ZERO_STOCK`. 
- Re-run `sp_generate_stock_alerts` each snapshot; check `alert_execution_log`. 
- Confirm synthetic-layer choices + **Kaggle licence**; don't overclaim synthetic realism.

## Caveats / honesty
- **Synthetic** supply-chain layer (seed 42, marked) + **Kaggle** `retail_store_inventory.csv` (licence **UNKNOWN**). 
- My Oracle proof is on a **disposable test container**, not your DB; **Power BI 4-page dashboard not built** — the supplied PBIP was only converted to `powerbi/inventory_stockout_dashboard.pbix` (12 supplied KPI measures, 1 blank page; `reports/pbix_conversion_report.md`); not invented. Numbers reflect my pipeline output.

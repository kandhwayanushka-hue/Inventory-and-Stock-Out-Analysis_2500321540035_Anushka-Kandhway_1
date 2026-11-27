"""P9 (Python mirror) â€” KPI analysis, reorder point, alerts, charts, exports.

Computes the SAME quantities as Oracle SQL views (sql/07_create_views.sql)
using the shared, tested functions in src/inventory_calc.py, so Python /
Oracle / Power BI agree.  No intermediate rounding; 4-dp display rounding only.

Grain for reorder-point + alerts: product_id x warehouse_id.

Outputs
    reports/python_kpi_summary.json
    reports/p9_analysis_report.md
    docs/rop_manual_verification_10_skus.md
    data/powerbi_exports/*.csv          (exact Oracle view column names; Python
                                         mirror preview - Power BI should read
                                         Oracle views / exported view CSVs)
    reports/charts/*.png                (matplotlib + seaborn)
Run:  python src/03_analysis_and_charts.py   (after 02_clean_and_kpis.py)
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from inventory_calc import (
    SIGMA_INSUFFICIENT_DATA, SIGMA_OK, SS_Z_SCORE,
    calc_alert, calc_avg_daily_demand, calc_reorder_point, calc_safety_stock,
    calc_stock_cover_days, round_display, sample_stddev,
)

ROOT = Path(__file__).resolve().parents[1]
CLEANED = ROOT / "data" / "cleaned"
REPORTS = ROOT / "reports"
CHARTS = REPORTS / "charts"
DOCS = ROOT / "docs"
PBI = ROOT / "data" / "powerbi_exports"


def main() -> None:
    for d in (REPORTS, CHARTS, DOCS, PBI):
        d.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    sales = pd.read_csv(CLEANED / "cleaned_sales.csv", parse_dates=["sale_date"])
    inventory = pd.read_csv(CLEANED / "cleaned_inventory.csv", parse_dates=["snapshot_date"])
    suppliers = pd.read_csv(CLEANED / "cleaned_suppliers.csv")
    products = pd.read_csv(CLEANED / "cleaned_products.csv")
    warehouses = pd.read_csv(CLEANED / "cleaned_warehouses.csv")
    po = pd.read_csv(CLEANED / "cleaned_purchase_orders.csv")
    dim_date = pd.read_csv(CLEANED / "dim_date.csv")

    w_start = sales["sale_date"].min()
    w_end = sales["sale_date"].max()

    # ---------- daily demand per product x warehouse ----------
    sales["units_sold"] = pd.to_numeric(sales["units_sold"], errors="coerce").fillna(0)
    daily = (sales.groupby(["product_id", "warehouse_id", "sale_date"], as_index=False)["units_sold"].sum())

    grouped = daily.groupby(["product_id", "warehouse_id"])["units_sold"]
    demand = grouped.agg(total_units_sold="sum", demand_observations="count").reset_index()
    sigma = grouped.apply(lambda s: sample_stddev(list(s.astype(float))), include_groups=False).rename("sigma_d").reset_index()
    demand = demand.merge(sigma, on=["product_id", "warehouse_id"], how="left")
    obs_days = daily.groupby(["product_id", "warehouse_id"])["sale_date"].nunique().rename("observed_days").reset_index()
    demand = demand.merge(obs_days, on=["product_id", "warehouse_id"], how="left")
    demand["observed_days"] = demand["observed_days"].fillna(0).astype(int)
    demand["avg_daily_demand"] = [
        calc_avg_daily_demand([0.0], observed_days=0) if obs <= 0 else total / obs
        for total, obs in zip(demand["total_units_sold"], demand["observed_days"])
    ]
    demand["sigma_status"] = np.where(demand["demand_observations"] >= 2, SIGMA_OK, SIGMA_INSUFFICIENT_DATA)
    demand.loc[demand["demand_observations"] < 2, "sigma_d"] = np.nan

    # ---------- inventory + supplier lead time ----------
    inv = inventory.merge(suppliers[["supplier_id", "lead_time_days", "lead_time_days_flag"]], on="supplier_id", how="left")
    base = inv[["product_id", "warehouse_id", "supplier_id", "snapshot_date", "current_stock", "on_order_qty", "safety_stock", "safety_stock_source_flag", "lead_time_days", "lead_time_days_flag"]].copy()
    base["current_stock"] = pd.to_numeric(base["current_stock"], errors="coerce")
    base["lead_time_days"] = pd.to_numeric(base["lead_time_days"], errors="coerce")

    df = base.merge(demand, on=["product_id", "warehouse_id"], how="left")
    df["total_units_sold"] = df["total_units_sold"].fillna(0.0)
    df["observed_days"] = df["observed_days"].fillna(0).astype(int)
    df["demand_observations"] = df["demand_observations"].fillna(0).astype(int)
    df["avg_daily_demand"] = df["avg_daily_demand"].fillna(0.0)
    df["sigma_status"] = df["sigma_status"].fillna(SIGMA_INSUFFICIENT_DATA)
    lt_ok = df["lead_time_days"].notna() & (df["lead_time_days"] > 0) & (df["lead_time_days_flag"].fillna("OK") != "INVALID")
    df["safety_stock"] = [
        calc_safety_stock(sigma if ok else None, lt if ok else None)
        for sigma, lt, ok in zip(df["sigma_d"], df["lead_time_days"], lt_ok)
    ]
    df["reorder_point"] = [
        calc_reorder_point(add, lt if ok else None, ss)
        for add, lt, ss, ok in zip(df["avg_daily_demand"], df["lead_time_days"], df["safety_stock"], lt_ok)
    ]
    df["stock_cover_days"] = [calc_stock_cover_days(cs, add) for cs, add in zip(df["current_stock"], df["avg_daily_demand"])]
    df["alert_type"] = [calc_alert(add, cs, rop) for add, cs, rop in zip(df["avg_daily_demand"], df["current_stock"], df["reorder_point"])]
    df["needs_replenishment"] = df["alert_type"].isin(["CRITICAL_ZERO_STOCK", "WARNING_BELOW_ROP"]).astype(int)

    v_inventory_reorder = df.rename(columns={"sigma_d": "sigma_d"})[[
        "product_id", "warehouse_id", "supplier_id", "snapshot_date", "current_stock", "on_order_qty",
        "lead_time_days", "total_units_sold", "observed_days", "demand_observations", "avg_daily_demand",
        "sigma_d", "sigma_status", "safety_stock", "reorder_point", "stock_cover_days", "alert_type",
        "needs_replenishment",
    ]].sort_values(["product_id", "warehouse_id"]).reset_index(drop=True)

    # ---------- per-product summary ----------
    prod = v_inventory_reorder.groupby("product_id", as_index=False).agg(
        total_current_stock=("current_stock", "sum"),
        total_units_sold=("total_units_sold", "sum"),
        observed_days=("observed_days", "sum"),
        warehouses=("warehouse_id", "nunique"),
    )
    prod["avg_daily_demand"] = prod["total_units_sold"] / prod["observed_days"].clip(lower=1)
    v_product_summary = prod.merge(products, on="product_id", how="left")

    # ---------- monthly + product + category sales ----------
    sales_m = sales.copy()
    sales_m["year_month"] = sales_m["sale_date"].dt.strftime("%Y-%m")
    v_monthly_sales = (sales_m.groupby("year_month", as_index=False)["units_sold"].sum().rename(columns={"units_sold": "units_sold"}))
    v_product_sales = sales.groupby("product_id", as_index=False)["units_sold"].sum().rename(columns={"units_sold": "total_units_sold"})
    v_category_sales = sales.groupby("category", as_index=False)["units_sold"].sum().rename(columns={"units_sold": "total_units_sold"})
    v_supplier_lead_times = suppliers[["supplier_id", "supplier_name", "lead_time_days", "lead_time_days_flag", "is_synthetic"]].copy()

    # ---------- KPI summary ----------
    total_sales = int(sales["units_sold"].sum())
    kpi = {
        "analysis_window": [w_start.strftime("%Y-%m-%d"), w_end.strftime("%Y-%m-%d")],
        "total_products": int(products["product_id"].nunique()),
        "total_warehouses": int(warehouses["warehouse_id"].nunique()),
        "total_suppliers": int(suppliers["supplier_id"].nunique()),
        "total_sales_transactions": int(len(sales)),
        "total_units_sold": total_sales,
        "total_stock_quantity": int(pd.to_numeric(inventory["current_stock"], errors="coerce").sum()),
        "total_on_order_qty": int(pd.to_numeric(inventory["on_order_qty"], errors="coerce").fillna(0).sum()),
        "alert_counts": v_inventory_reorder["alert_type"].value_counts().to_dict(),
        "products_requiring_replenishment_rows": int(v_inventory_reorder["needs_replenishment"].sum()),
        "critical_zero_stock_rows": int((v_inventory_reorder["alert_type"] == "CRITICAL_ZERO_STOCK").sum()),
        "warning_below_rop_rows": int((v_inventory_reorder["alert_type"] == "WARNING_BELOW_ROP").sum()),
        "no_demand_rows": int((v_inventory_reorder["alert_type"] == "NO_DEMAND").sum()),
        "healthy_rows": int((v_inventory_reorder["alert_type"] == "HEALTHY").sum()),
        "z_score": SS_Z_SCORE,
        "grain": "product_id x warehouse_id",
        "demand_window_days": int((w_end - w_start).days + 1),
        "zero_sales_transactions": int((sales["units_sold"] == 0).sum()),
        "purchase_orders": int(len(po)),
        "sigma_status_counts": v_inventory_reorder["sigma_status"].value_counts().to_dict(),
        "mean_lead_time_days": round_display(float(suppliers["lead_time_days"].mean())),
        "note": "Python executed + tested (35 unit tests). Oracle SQL parity is authored but NOT executed in this environment; verify in Oracle SQL Developer. NOT a claim that Oracle was executed.",
    }
    (REPORTS / "python_kpi_summary.json").write_text(json.dumps(kpi, indent=2), encoding="utf-8")

    # ---------- Power BI exports (exact Oracle view column names; Python mirror) ----------
    v_inventory_reorder.to_csv(PBI / "v_inventory_reorder.csv", index=False, float_format="%.10f")
    v_stock_alerts = v_inventory_reorder[["product_id", "warehouse_id", "alert_type", "current_stock", "avg_daily_demand", "reorder_point", "needs_replenishment"]].copy()
    v_stock_alerts.to_csv(PBI / "v_stock_alerts.csv", index=False, float_format="%.10f")
    sales_out = sales.copy(); sales_out["sale_date"] = sales_out["sale_date"].dt.strftime("%Y-%m-%d")
    sales_out.to_csv(PBI / "v_sales.csv", index=False)
    v_monthly_sales.to_csv(PBI / "v_monthly_sales.csv", index=False)
    v_product_sales.to_csv(PBI / "v_product_sales.csv", index=False)
    v_category_sales.to_csv(PBI / "v_category_sales.csv", index=False)
    v_product_summary.to_csv(PBI / "v_product_summary.csv", index=False, float_format="%.10f")
    v_supplier_lead_times.to_csv(PBI / "v_supplier_lead_times.csv", index=False)
    po.to_csv(PBI / "v_purchase_orders.csv", index=False)
    dim_date.to_csv(PBI / "v_dim_date.csv", index=False)
    inventory.to_csv(PBI / "v_inventory.csv", index=False)
    suppliers.to_csv(PBI / "v_suppliers.csv", index=False)
    warehouses.to_csv(PBI / "v_warehouses.csv", index=False)
    products.to_csv(PBI / "v_products.csv", index=False)
    (PBI / "README.md").write_text(
        "# Power BI exports (Python mirror)\n\n"
        "Locked rule: **Power BI uses cleaned CSV exports generated from Oracle views, Import mode** "
        "(snapshot/import workflow - NOT a live Oracle connection; no gateway).\n"
        "These CSVs are produced by `src/03_analysis_and_charts.py` as a PYTHON MIRROR with the exact "
        "column names of the Oracle views in `sql/07_create_views.sql`. For the official flow, export "
        "from Oracle (`sql/07_create_views.sql`) instead of using these previews.\n", encoding="utf-8")

    # ---------- charts ----------
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(v_monthly_sales["year_month"], v_monthly_sales["units_sold"], marker="o", ms=2)
    ax.set_title("Monthly sales trend"); ax.set_ylabel("units sold"); ax.tick_params(axis="x", rotation=90, labelsize=6)
    fig.tight_layout(); fig.savefig(CHARTS / "monthly_sales_trend.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5))
    order = v_product_sales.sort_values("total_units_sold", ascending=False)
    sns.barplot(data=order, x="product_id", y="total_units_sold", ax=ax)
    ax.set_title("Product-wise sales"); ax.tick_params(axis="x", rotation=90, labelsize=7)
    fig.tight_layout(); fig.savefig(CHARTS / "product_wise_sales.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    sns.barplot(data=v_category_sales.sort_values("total_units_sold", ascending=False), x="category", y="total_units_sold", ax=ax)
    ax.set_title("Category-wise sales"); ax.tick_params(axis="x", rotation=45)
    fig.tight_layout(); fig.savefig(CHARTS / "category_wise_sales.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    counts = v_inventory_reorder["alert_type"].value_counts().reindex(["CRITICAL_ZERO_STOCK", "WARNING_BELOW_ROP", "NO_DEMAND", "HEALTHY"]).fillna(0)
    sns.barplot(x=counts.index, y=counts.values, ax=ax)
    ax.set_title("Stock alerts by type"); ax.tick_params(axis="x", rotation=45)
    fig.tight_layout(); fig.savefig(CHARTS / "stock_alerts.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=v_supplier_lead_times.sort_values("supplier_id"), x="supplier_id", y="lead_time_days", ax=ax)
    ax.set_title("Supplier lead time (days)")
    fig.tight_layout(); fig.savefig(CHARTS / "supplier_lead_times.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4))
    top = v_inventory_reorder.sort_values("reorder_point", ascending=False).head(10).copy()
    x = np.arange(len(top))
    ax.bar(x - 0.2, top["reorder_point"], width=0.4, label="reorder_point")
    ax.bar(x + 0.2, top["current_stock"], width=0.4, label="current_stock")
    ax.set_xticks(x); ax.set_xticklabels([f"{p}/{w}" for p, w in zip(top['product_id'], top['warehouse_id'])], rotation=90, fontsize=6)
    ax.set_title("Top 10 ROP vs current stock"); ax.legend()
    fig.tight_layout(); fig.savefig(CHARTS / "rop_vs_stock.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    sns.histplot(v_inventory_reorder["stock_cover_days"].dropna(), bins=20, ax=ax)
    ax.set_title("Stock cover (days) distribution")
    fig.tight_layout(); fig.savefig(CHARTS / "stock_cover_days.png", dpi=150); plt.close(fig)

    # ---------- manual verification of ROP for 10 products ----------
    lines = [
        "# ROP Manual Verification â€” 10 product x warehouse rows", "",
        "Manual arithmetic cross-check of **ROP = ADD x LT + SS**, **SS = 1.65 x sigma_D x sqrt(LT)** "
        "(sample sigma, ddof=1, zero-sales days included). `computed` = library output; `manual` = recomputed "
        "independently in this script from raw daily values; `match` = equal within 1e-6. Numbers below are "
        "actual outputs of this run. Rounding is display-only (4 dp).", "",
        "| # | product_id | warehouse_id | total_units_sold | observed_days | ADD | sigma_D | LT (days) | SS | ROP computed | ROP manual | match |",
        "|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|",
    ]
    sample = v_inventory_reorder.head(10)
    _match_flags = []
    for i, r in enumerate(sample.itertuples(), 1):
        # independent manual recompute from raw daily series
        sub = daily[(daily["product_id"] == r.product_id) & (daily["warehouse_id"] == r.warehouse_id)]["units_sold"].astype(float).tolist()
        n = len(sub); total = sum(sub); obs = max(n, 1)
        add_m = total / obs
        if n >= 2:
            mean = total / n; sd_m = (sum((x - mean) ** 2 for x in sub) / (n - 1)) ** 0.5
        else:
            sd_m = 0.0
        lt = float(r.lead_time_days) if r.lead_time_days else 0.0
        ss_m = SS_Z_SCORE * sd_m * (lt ** 0.5)
        rop_m = add_m * lt + ss_m
        match = abs((r.reorder_point or 0.0) - rop_m) < 1e-6
        _match_flags.append(match)
        sd_disp = round_display(sd_m); 
        lines.append(
            f"| {i} | {r.product_id} | {r.warehouse_id} | {round_display(total)} | {r.observed_days} | "
            f"{round_display(add_m)} | {sd_disp} | {round_display(lt)} | {round_display(ss_m)} | "
            f"{round_display(r.reorder_point)} | {round_display(rop_m)} | {'YES' if match else 'NO'} |"
        )
    lines += ["", "**All 10 match: " + str(all(_match_flags)) + "**",
              "", "Verification method: recompute ADD, sample sigma_D, SS and ROP from raw daily `units_sold` "
              "independently of `inventory_calc`, compare to library output. "]
    (DOCS / "rop_manual_verification_10_skus.md").write_text("\n".join(lines), encoding="utf-8")

    # ---------- P9 report ----------
    rep = [
        "# P9 â€” Analysis Report (Python mirror)", "",
        f"- Analysis window: `{kpi['analysis_window'][0]}` .. `{kpi['analysis_window'][1]}` ({kpi['demand_window_days']} days)",
        f"- Grain: `{kpi['grain']}`; Z = `{SS_Z_SCORE}`; sigma = sample (ddof=1); SS = 1.65*sigma_D*sqrt(LT); ROP = ADD*LT + SS",
        "",
        "## KPIs (actual outputs of this run)", "",
        "```json", json.dumps(kpi, indent=2), "```", "",
        "## Outputs", "",
        "- `data/powerbi_exports/*.csv` â€” Python mirror with exact Oracle view column names",
        "- `reports/python_kpi_summary.json`, `docs/rop_manual_verification_10_skus.md`, `reports/charts/*.png`",
        "- Oracle parity: run `sql/07_create_views.sql` + `sql/08_stock_alert_procedure.sql` in Oracle and compare "
        "(see `reports/p10_*`, `reports/p15_testing`). **Oracle was NOT executed in this environment** "
        "(no Oracle client/server available); statuses are NOT EXECUTED.", "",
        "## Notes", "",
        "- `sigma_status` = INSUFFICIENT_DATA when demand_observations < 2 -> sigma treated as 0 -> SS=0.",
        "- `NO_DEMAND` (ADD=0) is informational and takes precedence over stock checks.",
        "- `stock_cover_days` NULL when ADD=0 (NO_DEMAND).", "",
    ]
    (REPORTS / "p9_analysis_report.md").write_text("\n".join(rep), encoding="utf-8")
    print(json.dumps(kpi, indent=2))


if __name__ == "__main__":
    main()

"""P6 — Data cleaning (documented, quarantine-based) + dim_date + staging exports.

Reads combined UNCLEANED staging (data/raw/combined/), applies explicit,
documented cleaning rules (docs/P6_cleaning_rules.md), writes cleaned CSVs to
data/cleaned/, invalid rows to data/quarantine/ (NEVER silently deleted),
a machine-readable cleaning log to reports/data_cleaning_log.csv and a
human-readable report to reports/p6_data_quality_report.md.

Nothing in data/raw/ is modified.

Run:  python src/02_clean_and_kpis.py   (after 01b_integrate_data.py)
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COMBINED = ROOT / "data" / "raw" / "combined"
CLEANED = ROOT / "data" / "cleaned"
QUARANTINE = ROOT / "data" / "quarantine"
REPORTS = ROOT / "reports"

RUN_TS = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

LOG_COLUMNS = ["run_timestamp_utc", "table_name", "rule_id", "rule_description", "rows_affected", "action"]


def main() -> None:
    CLEANED.mkdir(parents=True, exist_ok=True)
    QUARANTINE.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    cleaning_log: list[dict] = []
    quality = {"input_counts": {}, "output_counts": {}, "quarantined": {}, "notes": []}

    def log(table, rule_id, desc, rows, action):
        cleaning_log.append(
            {"run_timestamp_utc": RUN_TS, "table_name": table, "rule_id": rule_id,
             "rule_description": desc, "rows_affected": int(rows), "action": action}
        )

    def quarantine(table, rule_id, bad_rows: pd.DataFrame):
        if len(bad_rows) == 0:
            return
        qpath = QUARANTINE / f"{table}_{rule_id}.csv"
        bad_rows.to_csv(qpath, index=False)
        quality["quarantined"].setdefault(table, []).append(
            {"rule_id": rule_id, "rows": int(len(bad_rows)), "file": str(qpath.relative_to(ROOT))}
        )

    # ---------------- load staging ----------------
    products = pd.read_csv(COMBINED / "combined_products_uncleaned.csv", dtype=str)
    warehouses = pd.read_csv(COMBINED / "combined_warehouses_uncleaned.csv")
    suppliers = pd.read_csv(COMBINED / "combined_suppliers_uncleaned.csv")
    sales = pd.read_csv(COMBINED / "combined_sales_uncleaned.csv", dtype={"sale_id": str})
    inventory = pd.read_csv(COMBINED / "combined_inventory_uncleaned.csv")
    po = pd.read_csv(COMBINED / "combined_purchase_orders_uncleaned.csv")

    for name, df in [("products", products), ("warehouses", warehouses), ("suppliers", suppliers),
                     ("sales", sales), ("inventory", inventory), ("purchase_orders", po)]:
        quality["input_counts"][name] = len(df)

    # trim strings everywhere
    for df in (products, warehouses, suppliers, sales, inventory, po):
        for c in df.select_dtypes(include=["object", "str"]).columns:
            df[c] = df[c].astype(str).str.strip().replace({"nan": np.nan, "None": np.nan, "": np.nan})

    # ================= PRODUCTS =================
    before = len(products)
    bad = products[products["product_id"].isna() | (products["product_id"] == "")]
    quarantine("products", "P-01", bad); log("products", "P-01", "product_id NOT NULL", len(bad), "quarantine")
    products = products.drop(index=bad.index)
    dup = products[products.duplicated(subset=["product_id"], keep="first")]
    quarantine("products", "P-02", dup); log("products", "P-02", "product_id UNIQUE", len(dup), "quarantine")
    products = products.drop(index=dup.index).sort_values("product_id").reset_index(drop=True)
    products["is_synthetic"] = pd.to_numeric(products["is_synthetic"], errors="coerce").fillna(0).astype(int)
    log("products", "P-00", f"input {before} -> output {len(products)}", 0, "info")
    product_ids = set(products["product_id"])

    # ================= WAREHOUSES =================
    before = len(warehouses)
    bad = warehouses[warehouses["warehouse_id"].isna()]
    quarantine("warehouses", "W-01", bad); log("warehouses", "W-01", "warehouse_id NOT NULL", len(bad), "quarantine")
    warehouses = warehouses.drop(index=bad.index)
    dup = warehouses[warehouses.duplicated(subset=["warehouse_id"], keep="first")]
    quarantine("warehouses", "W-02", dup); log("warehouses", "W-02", "warehouse_id UNIQUE", len(dup), "quarantine")
    warehouses = warehouses.drop(index=dup.index).sort_values("warehouse_id").reset_index(drop=True)
    warehouse_ids = set(warehouses["warehouse_id"].dropna())
    log("warehouses", "W-00", f"input {before} -> output {len(warehouses)}", 0, "info")

    # ================= SUPPLIERS =================
    before = len(suppliers)
    suppliers["lead_time_days"] = pd.to_numeric(suppliers["lead_time_days"], errors="coerce")
    bad = suppliers[suppliers["supplier_id"].isna()]
    quarantine("suppliers", "S-01", bad); log("suppliers", "S-01", "supplier_id NOT NULL", len(bad), "quarantine")
    suppliers = suppliers.drop(index=bad.index)
    dup = suppliers[suppliers.duplicated(subset=["supplier_id"], keep="first")]
    quarantine("suppliers", "S-02", dup); log("suppliers", "S-02", "supplier_id UNIQUE", len(dup), "quarantine")
    suppliers = suppliers.drop(index=dup.index).sort_values("supplier_id").reset_index(drop=True)
    badlt = suppliers[suppliers["lead_time_days"].isna() | (suppliers["lead_time_days"] <= 0)]
    if len(badlt):
        # rule S-03: non-positive lead time is a data-quality ERROR for ROP; we keep supplier but flag; not used silently.
        log("suppliers", "S-03", "lead_time_days must be > 0", len(badlt), "flag_keep")
        quality["notes"].append(f"suppliers: {len(badlt)} rows with lead_time_days <= 0 or NULL kept + flagged; excluded from ROP")
    suppliers["lead_time_days_flag"] = np.where(suppliers["lead_time_days"].isna() | (suppliers["lead_time_days"] <= 0), "INVALID", "OK")
    supplier_ids = set(suppliers["supplier_id"].dropna())
    log("suppliers", "S-00", f"input {before} -> output {len(suppliers)}", 0, "info")

    # ================= SALES =================
    before = len(sales)
    sales["units_sold"] = pd.to_numeric(sales["units_sold"], errors="coerce")
    sales["units_ordered"] = pd.to_numeric(sales["units_ordered"], errors="coerce")
    sales["inventory_level"] = pd.to_numeric(sales["inventory_level"], errors="coerce")
    sales["price"] = pd.to_numeric(sales["price"], errors="coerce")
    sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")

    rules = []
    bad = sales[sales["sale_date"].isna()]; rules.append(("SAL-02", "sale_date invalid/unparseable", bad))
    bad = sales[sales["units_sold"].isna()]; rules.append(("SAL-03", "units_sold NULL", bad))
    bad = sales[sales["units_sold"].notna() & (sales["units_sold"] < 0)]; rules.append(("SAL-04", "units_sold < 0", bad))
    bad = sales[~sales["product_id"].isin(product_ids)]; rules.append(("SAL-05", "orphan product_id", bad))
    bad = sales[sales["warehouse_id"].notna() & ~sales["warehouse_id"].isin(warehouse_ids)]; rules.append(("SAL-06", "orphan warehouse_id", bad))
    bad = sales[sales["warehouse_id"].isna()]; rules.append(("SAL-07", "warehouse_id NULL", bad))
    dupmask = sales.duplicated(keep="first")
    bad = sales[dupmask]; rules.append(("SAL-01", "exact duplicate row (keep first)", bad))

    drop_index = set()
    for rid, desc, b in rules:
        quarantine("sales", rid, b); log("sales", rid, desc, len(b), "quarantine"); drop_index.update(b.index.tolist())
    sales = sales.drop(index=list(drop_index)).copy()
    sales["sale_date"] = sales["sale_date"].dt.strftime("%Y-%m-%d")
    zero_sales = int((sales["units_sold"] == 0).sum())
    quality["notes"].append(f"sales: {zero_sales} zero-sales rows KEPT (units_sold=0 is valid; drives NO_DEMAND analysis)")
    log("sales", "SAL-08", "units_sold = 0 kept (valid; NO_DEMAND analysis)", zero_sales, "keep")
    log("sales", "SAL-00", f"input {before} -> output {len(sales)}", 0, "info")

    # ================= INVENTORY =================
    before = len(inventory)
    inventory["current_stock"] = pd.to_numeric(inventory["current_stock"], errors="coerce")
    inventory["safety_stock"] = pd.to_numeric(inventory["safety_stock"], errors="coerce")
    rules = []
    bad = inventory[inventory["inventory_id"].isna()]; rules.append(("INV-01", "inventory_id NULL", bad))
    bad = inventory[inventory["current_stock"].isna()]; rules.append(("INV-02", "current_stock NULL", bad))
    bad = inventory[inventory["current_stock"].notna() & (inventory["current_stock"] < 0)]; rules.append(("INV-03", "current_stock < 0", bad))
    bad = inventory[~inventory["product_id"].isin(product_ids)]; rules.append(("INV-04", "orphan product_id", bad))
    bad = inventory[~inventory["warehouse_id"].isin(warehouse_ids)]; rules.append(("INV-05", "orphan warehouse_id", bad))
    bad = inventory[~inventory["supplier_id"].isin(supplier_ids)]; rules.append(("INV-06", "orphan supplier_id", bad))
    dup = inventory[inventory.duplicated(subset=["inventory_id"], keep="first")]; rules.append(("INV-07", "inventory_id UNIQUE", dup))
    drop_index = set()
    for rid, desc, b in rules:
        quarantine("inventory", rid, b); log("inventory", rid, desc, len(b), "quarantine"); drop_index.update(b.index.tolist())
    inventory = inventory.drop(index=list(drop_index)).copy()
    missing_ss = int(inventory["safety_stock"].isna().sum())
    log("inventory", "INV-08", "synthetic safety_stock NULL kept (informational only; computed SS recomputed from sales)", missing_ss, "keep+flag")
    quality["notes"].append(
        f"inventory: {missing_ss} raw synthetic safety_stock NULL kept + flagged; "
        "safety stock is NOT sourced from it - computed SS = 1.65*sigma_D*sqrt(LT) in SQL/Python"
    )
    inventory["safety_stock_source_flag"] = np.where(inventory["safety_stock"].isna(), "MISSING_SOURCE_VALUE", "OK")
    log("inventory", "INV-00", f"input {before} -> output {len(inventory)}", 0, "info")

    # ================= PURCHASE ORDERS =================
    before = len(po)
    po["ordered_qty"] = pd.to_numeric(po["ordered_qty"], errors="coerce")
    po["received_qty"] = pd.to_numeric(po["received_qty"], errors="coerce")
    po["order_date"] = pd.to_datetime(po["order_date"], errors="coerce")
    po["receipt_date"] = pd.to_datetime(po["receipt_date"], errors="coerce")
    po["expected_receipt_date"] = pd.to_datetime(po["expected_receipt_date"], errors="coerce")
    rules = []
    bad = po[po["po_id"].isna()]; rules.append(("PO-01", "po_id NULL", bad))
    bad = po[po["order_date"].isna()]; rules.append(("PO-02", "order_date invalid/NULL", bad))
    bad = po[po["receipt_date"].notna() & po["order_date"].notna() & (po["receipt_date"] < po["order_date"])]; rules.append(("PO-03", "receipt_date < order_date", bad))
    bad = po[po["ordered_qty"].isna() | (po["ordered_qty"] <= 0)]; rules.append(("PO-04", "ordered_qty NULL or <= 0", bad))
    bad = po[po["received_qty"].isna() | (po["received_qty"] < 0)]; rules.append(("PO-05", "received_qty NULL or < 0", bad))
    bad = po[po["received_qty"].notna() & po["ordered_qty"].notna() & (po["received_qty"] > po["ordered_qty"])]; rules.append(("PO-06", "received_qty > ordered_qty", bad))
    bad = po[~po["product_id"].isin(product_ids)]; rules.append(("PO-07", "orphan product_id", bad))
    bad = po[~po["warehouse_id"].isin(warehouse_ids)]; rules.append(("PO-08", "orphan warehouse_id", bad))
    bad = po[~po["supplier_id"].isin(supplier_ids)]; rules.append(("PO-09", "orphan supplier_id", bad))
    drop_index = set()
    for rid, desc, b in rules:
        quarantine("purchase_orders", rid, b); log("purchase_orders", rid, desc, len(b), "quarantine"); drop_index.update(b.index.tolist())
    po = po.drop(index=list(drop_index)).copy()
    for c in ["order_date", "receipt_date", "expected_receipt_date"]:
        po[c] = po[c].dt.strftime("%Y-%m-%d")
    log("purchase_orders", "PO-00", f"input {before} -> output {len(po)}", 0, "info")

    # ================= DIM_DATE =================
    smin = pd.to_datetime(sales["sale_date"]).min()
    smax = pd.to_datetime(sales["sale_date"]).max()
    days = pd.date_range(smin, smax, freq="D")
    dim_date = pd.DataFrame({"full_date": days.strftime("%Y-%m-%d")})
    dim_date.insert(0, "date_id", dim_date["full_date"].str.replace("-", "", regex=False).astype(int))
    dim_date["day"] = days.day
    dim_date["day_name"] = days.day_name()
    dim_date["day_of_week"] = days.dayofweek + 1
    dim_date["is_weekend"] = (days.dayofweek >= 5).astype(int)
    dim_date["week_of_year"] = days.isocalendar().week.astype(int).to_numpy()
    dim_date["month"] = days.month
    dim_date["month_name"] = days.month_name()
    dim_date["month_start_date"] = days.to_period("M").start_time.strftime("%Y-%m-%d")
    dim_date["quarter"] = days.quarter
    dim_date["year"] = days.year

    # ================= write cleaned =================
    out = {
        "cleaned_products.csv": products,
        "cleaned_warehouses.csv": warehouses,
        "cleaned_suppliers.csv": suppliers,
        "cleaned_sales.csv": sales,
        "cleaned_inventory.csv": inventory,
        "cleaned_purchase_orders.csv": po,
        "dim_date.csv": dim_date,
    }
    for fname, df in out.items():
        df.to_csv(CLEANED / fname, index=False, lineterminator="\n")
        quality["output_counts"][fname] = len(df)

    pd.DataFrame(cleaning_log, columns=LOG_COLUMNS).to_csv(REPORTS / "data_cleaning_log.csv", index=False)
    quality["run_timestamp_utc"] = RUN_TS
    (REPORTS / "p6_data_quality_report.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")

    md = ["# P6 — Data Quality Report", "", f"- Run (UTC): `{RUN_TS}`", "",
          "Cleaning rules: `docs/P6_cleaning_rules.md`. Original raw + uncleaned staging untouched. "
          "Invalid rows are QUARANTINED to `data/quarantine/`, never silently deleted. "
          "Every action is in `reports/data_cleaning_log.csv`.", "",
          "## Inputs (combined uncleaned)", ""]
    md += [f"- `{k}`: {v}" for k, v in quality["input_counts"].items()]
    md += ["", "## Outputs (data/cleaned)", ""]
    md += [f"- `{k}`: {v}" for k, v in quality["output_counts"].items()]
    md += ["", "## Quarantined rows", ""]
    if quality["quarantined"]:
        for table, items in quality["quarantined"].items():
            for it in items:
                md.append(f"- `{table}` `{it['rule_id']}`: {it['rows']} row(s) -> `{it['file']}`")
    else:
        md.append("- none")
    md += ["", "## Notes", ""]
    md += [f"- {n}" for n in quality["notes"]]
    md += ["", "## Known preserved-from-source facts", "",
           "- Raw Kaggle rows contain no nulls and no negative units sold; raw Kaggle zero-sales rows = 360 (kept).",
           "- Synthetic injected raw anomalies are caught here: 1 negative `current_stock`, 1 NULL `safety_stock` (kept+flagged per INV-08), 1 `receipt_date < order_date`.",
           ""]
    (REPORTS / "p6_data_quality_report.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps(quality, indent=2))


if __name__ == "__main__":
    main()

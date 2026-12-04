"""P4B — Data integration into combined UNCLEANED staging CSVs.

Rebuilt faithfully to the project's P4B contract:
  * Original Kaggle file is read-only; SHA-256 verified before AND after.
  * Synthetic inputs (data/synthetic/*.csv) read read-only.
  * Headers normalized to lower_snake_case; types normalized.
  * warehouse_id (WH001..WH020) mapped onto sales via (store_id, region)
    against synthetic warehouses; sales flagged warehouse_is_synthetic=1.
  * Provenance columns kept: data_source, is_synthetic (+ warehouse_is_synthetic).
  * Foreign-key referential integrity checked WITHOUT cleaning (8 checks).
  * NO duplicates/invalid values silently removed or altered; anomalies
    (1 negative stock, 1 missing safety_stock, 1 invalid PO date,
    N zero-sales rows) preserved for the downstream P6 cleaning stage.
  * No SQLite. No database at this stage. CSV staging only.

Run:  python src/01b_integrate_data.py   (after 01_generate_synthetic_data.py)
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_KAGGLE = ROOT / "data" / "raw" / "kaggle" / "retail_store_inventory.csv"
SYNTHETIC_DIR = ROOT / "data" / "synthetic"
COMBINED_DIR = ROOT / "data" / "raw" / "combined"
REPORTS_DIR = ROOT / "reports"


def sha256_of_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snake(cols) -> list[str]:
    return [str(c).strip().lower().replace(" ", "_").replace("/", "_") for c in cols]


def main() -> None:
    COMBINED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    raw_before = sha256_of_file(RAW_KAGGLE)

    # ---------------- raw Kaggle sales (read-only) ----------------
    sales = pd.read_csv(RAW_KAGGLE, dtype=str)
    sales.columns = snake(sales.columns)
    rename_sales = {"date": "sale_date", "holiday_promotion": "holiday_promotion"}
    sales = sales.rename(columns=rename_sales)

    sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    sales["store_id"] = sales["store_id"].str.strip()
    sales["product_id"] = sales["product_id"].str.strip()
    sales["category"] = sales["category"].str.strip()
    sales["region"] = sales["region"].str.strip()
    for c in ["inventory_level", "units_sold", "units_ordered", "holiday_promotion"]:
        sales[c] = pd.to_numeric(sales[c], errors="coerce").astype("Int64")
    for c in ["demand_forecast", "price", "discount", "competitor_pricing"]:
        sales[c] = pd.to_numeric(sales[c], errors="coerce").astype("Float64")
    sales["weather_condition"] = sales["weather_condition"].str.strip()
    sales["seasonality"] = sales["seasonality"].str.strip()

    # ---------------- synthetic inputs (read-only) ----------------
    suppliers = pd.read_csv(SYNTHETIC_DIR / "synthetic_suppliers.csv")
    warehouses = pd.read_csv(SYNTHETIC_DIR / "synthetic_warehouses.csv")
    inventory = pd.read_csv(SYNTHETIC_DIR / "synthetic_inventory.csv")
    purchase_orders = pd.read_csv(SYNTHETIC_DIR / "synthetic_purchase_orders.csv")
    for df in (suppliers, warehouses, inventory, purchase_orders):
        df.columns = snake(df.columns)

    # ---------------- warehouse mapping: (store_id, region) -> warehouse_id ----------------
    wh_map = {(str(r.store_id), str(r.region)): r.warehouse_id for r in warehouses.itertuples()}
    sales["warehouse_id"] = [wh_map.get((s, r)) for s, r in zip(sales["store_id"], sales["region"])]

    # ---------------- combined products (20 Kaggle products) ----------------
    products = pd.DataFrame(
        {
            "product_id": sorted(sales["product_id"].dropna().unique()),
        }
    )
    products["data_source"] = "kaggle"
    products["is_synthetic"] = 0
    # NOTE: this Kaggle source has NO stable product name / category / price per
    # product (category & price vary per transaction). They remain sales-level
    # attributes; nothing is invented on the products table.

    # surrogate sale_id (documented; original row order preserved) + provenance
    n_sales = len(sales)
    sales = sales.assign(sale_id=[f"SALE{i:06d}" for i in range(1, n_sales + 1)])
    sales["data_source"] = "kaggle"
    sales["is_synthetic"] = 0
    sales["warehouse_is_synthetic"] = 1

    sale_cols = [
        "sale_id", "sale_date", "store_id", "product_id", "category", "region",
        "warehouse_id", "inventory_level", "units_sold", "units_ordered",
        "demand_forecast", "price", "discount", "weather_condition",
        "holiday_promotion", "competitor_pricing", "seasonality",
        "data_source", "is_synthetic", "warehouse_is_synthetic",
    ]
    combined_sales = sales[sale_cols]

    # provenance normalisation for synthetic tables (keep raw values!)
    inv = inventory.copy()
    for c in ["current_stock", "on_order_qty", "safety_stock", "min_stock", "max_stock"]:
        if c in inv:
            inv[c] = pd.to_numeric(inv[c], errors="coerce")
    po = purchase_orders.copy()
    for c in ["ordered_qty", "received_qty"]:
        po[c] = pd.to_numeric(po[c], errors="coerce")

    # ---------------- write combined UNCLEANED staging ----------------
    products.to_csv(COMBINED_DIR / "combined_products_uncleaned.csv", index=False, lineterminator="\n")
    warehouses.to_csv(COMBINED_DIR / "combined_warehouses_uncleaned.csv", index=False, lineterminator="\n")
    suppliers.to_csv(COMBINED_DIR / "combined_suppliers_uncleaned.csv", index=False, lineterminator="\n")
    combined_sales.to_csv(COMBINED_DIR / "combined_sales_uncleaned.csv", index=False, lineterminator="\n")
    inv.to_csv(COMBINED_DIR / "combined_inventory_uncleaned.csv", index=False, lineterminator="\n")
    po.to_csv(COMBINED_DIR / "combined_purchase_orders_uncleaned.csv", index=False, lineterminator="\n")

    raw_after = sha256_of_file(RAW_KAGGLE)
    assert raw_before == raw_after, "Raw Kaggle file changed!"

    # ---------------- foreign-key verification WITHOUT cleaning (8 checks) ----------------
    def fk_check(child, fk_col, parent, pk_col, name):
        nonnull = child[child[fk_col].notna()]
        null_fks = int(child[fk_col].isna().sum())
        orphans = int((~nonnull[fk_col].isin(set(parent[pk_col].dropna()))).sum())
        return {
            "child_table": name, "fk_column": fk_col, "parent_table": parent.attrs.get("name", "?"),
            "checked_rows": len(child), "null_fks": null_fks, "orphan_fks": orphans,
            "status": "PASS" if null_fks == 0 and orphans == 0 else "FAIL",
        }

    products.attrs["name"] = "combined_products_uncleaned"
    warehouses.attrs["name"] = "combined_warehouses_uncleaned"
    suppliers.attrs["name"] = "combined_suppliers_uncleaned"

    fk_checks = [
        fk_check(combined_sales, "product_id", products, "product_id", "combined_sales_uncleaned"),
        fk_check(combined_sales, "warehouse_id", warehouses, "warehouse_id", "combined_sales_uncleaned"),
        fk_check(inv, "product_id", products, "product_id", "combined_inventory_uncleaned"),
        fk_check(inv, "warehouse_id", warehouses, "warehouse_id", "combined_inventory_uncleaned"),
        fk_check(inv, "supplier_id", suppliers, "supplier_id", "combined_inventory_uncleaned"),
        fk_check(po, "product_id", products, "product_id", "combined_purchase_orders_uncleaned"),
        fk_check(po, "warehouse_id", warehouses, "warehouse_id", "combined_purchase_orders_uncleaned"),
        fk_check(po, "supplier_id", suppliers, "supplier_id", "combined_purchase_orders_uncleaned"),
    ]
    fk_checks[1]["parent_table"] = "combined_warehouses_uncleaned"
    fk_checks[3]["parent_table"] = "combined_warehouses_uncleaned"
    fk_checks[4]["parent_table"] = "combined_suppliers_uncleaned"
    fk_checks[5]["parent_table"] = "combined_products_uncleaned"
    fk_checks[6]["parent_table"] = "combined_warehouses_uncleaned"
    fk_checks[7]["parent_table"] = "combined_suppliers_uncleaned"
    fk_checks[0]["parent_table"] = "combined_products_uncleaned"
    fk_checks[2]["parent_table"] = "combined_products_uncleaned"
    fk_all_passed = all(c["status"] == "PASS" for c in fk_checks)

    # ---------------- preserved anomalies ----------------
    neg_stock = int((pd.to_numeric(inv.get("current_stock"), errors="coerce") < 0).sum())
    missing_safety = int(pd.to_numeric(inv.get("safety_stock"), errors="coerce").isna().sum())
    po_dates = po.assign(
        order_date=pd.to_datetime(po["order_date"], errors="coerce"),
        receipt_date=pd.to_datetime(po["receipt_date"], errors="coerce"),
    )
    invalid_po = int((po_dates["receipt_date"].notna() & (po_dates["receipt_date"] < po_dates["order_date"])).sum())
    zero_sales = int((pd.to_numeric(combined_sales["units_sold"], errors="coerce") == 0).sum())

    anomalies = {
        "negative_current_stock": neg_stock,
        "missing_safety_stock": missing_safety,
        "po_receipt_before_order": invalid_po,
        "zero_sales_rows_preserved": zero_sales,
    }

    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out_rows = {
        "combined_products_uncleaned.csv": (len(products), len(products.columns), int((products["is_synthetic"] == 1).sum())),
        "combined_warehouses_uncleaned.csv": (len(warehouses), len(warehouses.columns), int((warehouses["is_synthetic"] == 1).sum())),
        "combined_suppliers_uncleaned.csv": (len(suppliers), len(suppliers.columns), int((suppliers["is_synthetic"] == 1).sum())),
        "combined_sales_uncleaned.csv": (len(combined_sales), len(combined_sales.columns), int((combined_sales["is_synthetic"] == 1).sum())),
        "combined_inventory_uncleaned.csv": (len(inv), len(inv.columns), int((pd.to_numeric(inv["is_synthetic"], errors="coerce") == 1).sum())),
        "combined_purchase_orders_uncleaned.csv": (len(po), len(po.columns), int((pd.to_numeric(po["is_synthetic"], errors="coerce") == 1).sum())),
    }

    summary = {
        "run_timestamp_utc": ts,
        "original_kaggle_file": str(RAW_KAGGLE.relative_to(ROOT)),
        "original_kaggle_rows": n_sales,
        "raw_kaggle_sha256_before": raw_before,
        "raw_kaggle_sha256_after": raw_after,
        "raw_kaggle_unmodified": raw_before == raw_after,
        "database_engine": "none_at_integration_stage_csv_staging_for_oracle_pipeline_no_sqlite",
        "combined_outputs": out_rows,
        "foreign_key_checks": fk_checks,
        "fk_all_passed": fk_all_passed,
        "preserved_anomalies": anomalies,
    }
    (REPORTS_DIR / "p4b_integration_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # ---------------- markdown report ----------------
    md = [
        "# Phase 4B (P4B) — Data Integration Summary Report (Uncleaned Staging)",
        "",
        f"- **Run Timestamp (UTC):** `{ts}`",
        f"- **Original Kaggle File:** `data/raw/kaggle/retail_store_inventory.csv` (`{n_sales}` rows, **unmodified**)",
        f"- **Raw Kaggle SHA-256 Verified:** `{raw_before}` (Before == After: `{raw_before == raw_after}`)",
        "- **Database Engine:** None at integration stage (CSV staging for Oracle SQL/PLSQL pipeline; **no SQLite used**)",
        "",
        "## 1. Combined Uncleaned Output Files (`data/raw/combined/`)",
        "",
        "| Output CSV File | Rows | Cols | Kaggle Rows (`is_synthetic=0`) | Synthetic Rows (`is_synthetic=1`) |",
        "| :--- | ---: | ---: | ---: | ---: |",
    ]
    kaggle_rows_map = {"combined_sales_uncleaned.csv": n_sales}
    for fname, (rows, cols, synth) in out_rows.items():
        kaggle_rows = kaggle_rows_map.get(fname, 0)
        # kaggle contribution
        if fname == "combined_products_uncleaned.csv":
            kaggle_rows = rows - synth
        md.append(f"| `{fname}` | {rows} | {cols} | {kaggle_rows} | {synth} |")
    md += [
        "",
        "## 2. Foreign-Key Referential Integrity Check (`product_id`, `supplier_id`, `warehouse_id`)",
        "",
        "| Child Table | FK Column | Parent Table | Checked Rows | Null FKs | Orphan FKs | Status |",
        "| :--- | :--- | :--- | ---: | ---: | ---: | :--- |",
    ]
    for c in fk_checks:
        md.append(f"| `{c['child_table']}` | `{c['fk_column']}` | `{c['parent_table']}` | {c['checked_rows']} | {c['null_fks']} | {c['orphan_fks']} | **{c['status']}** |")
    md += [
        "",
        "## 3. Uncleaned Anomalies Preserved for Downstream Cleaning Stage",
        "",
        "Per integration rules, no duplicates or invalid values were silently removed or altered in `data/raw/combined/`:",
        f"- **Negative stock records (`current_stock < 0`):** `{neg_stock}` preserved",
        f"- **Missing `safety_stock` (`NaN`):** `{missing_safety}` preserved",
        f"- **Invalid PO dates (`receipt_date < order_date`):** `{invalid_po}` preserved",
        f"- **Zero-sales transactions (`units_sold == 0`):** `{zero_sales}` preserved",
        "",
        "## 4. Verification",
        f"- `raw_kaggle_unmodified`: `{raw_before == raw_after}`",
        f"- `fk_all_passed`: `{fk_all_passed}`",
        "",
    ]
    (REPORTS_DIR / "p4b_integration_summary_report.md").write_text("\n".join(md), encoding="utf-8")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

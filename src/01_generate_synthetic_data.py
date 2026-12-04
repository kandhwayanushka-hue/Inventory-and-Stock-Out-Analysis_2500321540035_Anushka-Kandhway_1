"""P4 — Synthetic data generator (suppliers, warehouses, inventory, purchase orders).

Rebuildable, deterministic synthetic supply-chain data for the Inventory and
Stock-Out Analysis project.  Original Kaggle file is read-only and never
modified.  Every synthetic record is flagged ``data_source='synthetic'`` /
``is_synthetic=1``.  Fixed random seed: 42.

Outputs (data/synthetic/)
    synthetic_suppliers.csv          8 rows
    synthetic_warehouses.csv         20 rows (1:1 with Kaggle store x region combos)
    synthetic_inventory.csv          400 rows (20 products x 20 warehouses)
    synthetic_purchase_orders.csv    72 rows
    synthetic_generation_report.md   run metadata + injected raw anomalies

Raw-anomaly injection (mirrors preserved staging anomalies; NOT silently
deleted; the P4B/P6 stages quarantine/log them):
    inventory row 0        current_stock  -> -5   (negative stock)
    inventory row 1        safety_stock   -> NaN  (missing safety stock)
    purchase_orders row 0  receipt_date   -> order_date - 1 day (receipt < order)

Synthetic-only attributes are explicitly synthetic; nothing here is claimed to
come from the Kaggle source.  Run:  python src/01_generate_synthetic_data.py
"""

from __future__ import annotations

import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_KAGGLE = ROOT / "data" / "raw" / "kaggle" / "retail_store_inventory.csv"
OUT_DIR = ROOT / "data" / "synthetic"
REPORTS_DIR = ROOT / "reports"

SEED = 42
SNAPSHOT_DATE = None  # filled from raw data max date at runtime


def sha256_of_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    raw_before = sha256_of_file(RAW_KAGGLE)
    sales = pd.read_csv(RAW_KAGGLE)
    raw_after = sha256_of_file(RAW_KAGGLE)
    assert raw_before == raw_after, "Raw Kaggle file changed! It must remain untouched."

    sales.columns = [c.strip().lower().replace(" ", "_").replace("/", "_") for c in sales.columns]
    products = sorted(sales["product_id"].unique())
    date_col = sales["date"] if "date" in sales.columns else sales["sale_date"]
    combos = sorted({(str(s), str(r)) for s, r in zip(sales["store_id"], sales["region"])})
    snapshot_date = pd.to_datetime(date_col).max().date()
    data_start = pd.to_datetime(date_col).min().date()

    rng = np.random.default_rng(SEED)

    # ---------------- suppliers (8 synthetic) ----------------
    suppliers = pd.DataFrame(
        {
            "supplier_id": [f"SUP{i:03d}" for i in range(1, 9)],
            "supplier_name": [f"Synthetic Supplier {i}" for i in range(1, 9)],
            "lead_time_days": rng.integers(3, 15, size=8).astype(int),
            "contact_email": [f"supplier{i}@synthetic.example" for i in range(1, 9)],
            "payment_terms_days": [30] * 8,
            "supplier_rating": np.round(rng.uniform(3.0, 5.0, size=8), 2),
            "data_source": "synthetic",
            "is_synthetic": 1,
        }
    )
    suppliers.to_csv(OUT_DIR / "synthetic_suppliers.csv", index=False, lineterminator="\n")

    # ---------------- warehouses (20 synthetic, 1:1 store x region) ----------------
    cities = ["Bengaluru", "Mumbai", "Delhi", "Chennai", "Hyderabad", "Pune", "Kolkata", "Ahmedabad"]
    warehouses = pd.DataFrame(
        {
            "warehouse_id": [f"WH{i:03d}" for i in range(1, len(combos) + 1)],
            "store_id": [c[0] for c in combos],
            "region": [c[1] for c in combos],
            "warehouse_name": [f"Warehouse {c[0]} {c[1]}" for c in combos],
            "city": [cities[i % len(cities)] for i in range(len(combos))],
            "capacity_units": rng.integers(500, 5000, size=len(combos)).astype(int),
            "data_source": "synthetic",
            "is_synthetic": 1,
        }
    )
    warehouses.to_csv(OUT_DIR / "synthetic_warehouses.csv", index=False, lineterminator="\n")

    # product -> supplier assignment (deterministic given seed)
    product_supplier = {p: f"SUP{int(i) + 1:03d}" for p, i in zip(products, rng.integers(0, 8, size=len(products)))}

    # -------- per (product, warehouse-combo) average daily demand from Kaggle --------
    sales_units = pd.to_numeric(sales["units_sold"], errors="coerce").fillna(0)
    sales_dates = pd.to_datetime(sales["date"] if "date" in sales.columns else sales["sale_date"])
    key = pd.DataFrame({
        "product_id": sales["product_id"].astype(str).str.strip(),
        "store_id": sales["store_id"].astype(str).str.strip(),
        "region": sales["region"].astype(str).str.strip(),
        "units_sold": sales_units,
        "sale_date": sales_dates,
    })
    window_days = max((snapshot_date - data_start).days + 1, 1)
    combo_index = {c: i for i, c in enumerate(combos)}  # combo -> warehouse idx (WH%03d)
    add_lookup = {}
    grp = key.groupby(["product_id", "store_id", "region"])["units_sold"]
    totals = grp.sum(); counts = grp.count()
    for (prod, store, region), total in totals.items():
        obs = max(int(counts.get((prod, store, region), 0)), 1)
        add_lookup[(prod, (store, region))] = float(total) / obs

    # ---------------- inventory snapshot (20 x 20 = 400 synthetic) ----------------
    # current_stock is CALIBRATED synthetic data: add * LT * factor (factor ~ U(0.4, 3.0))
    # so some product/warehouse rows are healthy, some below ROP, some critical.
    wh_to_combo = {row.warehouse_id: (str(row.store_id), str(row.region)) for row in warehouses.itertuples()}
    lead_by_supplier = dict(zip(suppliers["supplier_id"], suppliers["lead_time_days"]))
    inv_rows = []
    n = 0
    for p in products:
        for wh in warehouses["warehouse_id"]:
            n += 1
            sup = product_supplier[p]
            lt = int(lead_by_supplier[sup])
            add = add_lookup.get((p, wh_to_combo[wh]), 0.0)
            factor = float(rng.uniform(0.4, 3.0))
            current_stock = max(0, int(round(add * lt * factor)))
            inv_rows.append(
                {
                    "inventory_id": f"INV{n:05d}",
                    "product_id": p,
                    "warehouse_id": wh,
                    "supplier_id": sup,
                    "snapshot_date": snapshot_date.isoformat(),
                    "current_stock": current_stock,
                    "on_order_qty": int(rng.integers(0, 120)),
                    "safety_stock": int(rng.integers(5, 50)),
                    "min_stock": int(rng.integers(0, 20)),
                    "max_stock": int(rng.integers(200, 800)),
                    "last_replenished_date": (snapshot_date - timedelta(days=int(rng.integers(1, 60)))).isoformat(),
                    "data_source": "synthetic",
                    "is_synthetic": 1,
                }
            )
    inventory = pd.DataFrame(inv_rows)
    # ---- inject raw anomalies (preserved downstream, never silently deleted) ----
    inventory.loc[inventory.index[0], "current_stock"] = -5                    # negative stock
    inventory.loc[inventory.index[1], "safety_stock"] = np.nan                 # missing safety stock
    inventory.to_csv(OUT_DIR / "synthetic_inventory.csv", index=False, lineterminator="\n")

    # ---------------- purchase orders (72 synthetic) ----------------
    po_rows = []
    statuses = ["ORDERED", "PARTIALLY_RECEIVED", "RECEIVED", "CANCELLED"]
    for i in range(1, 73):
        p = products[int(rng.integers(0, len(products)))]
        wh = warehouses["warehouse_id"].iloc[int(rng.integers(0, len(warehouses)))]
        sup = product_supplier[p]
        lt = int(suppliers.loc[suppliers["supplier_id"] == sup, "lead_time_days"].iloc[0])
        order_d = data_start + timedelta(days=int(rng.integers(0, max(1, (snapshot_date - data_start).days - 30))))
        status = statuses[int(rng.integers(0, len(statuses)))]
        ordered = int(rng.integers(10, 200))
        received = ordered if status == "RECEIVED" else (int(rng.integers(1, ordered)) if status == "PARTIALLY_RECEIVED" else 0)
        receipt = order_d + timedelta(days=lt)
        po_rows.append(
            {
                "po_id": f"PO{i:05d}",
                "po_number": f"PO-{order_d.year}-{i:04d}",
                "product_id": p,
                "warehouse_id": wh,
                "supplier_id": sup,
                "order_date": order_d.isoformat(),
                "expected_receipt_date": (order_d + timedelta(days=lt)).isoformat(),
                "receipt_date": receipt.isoformat() if status != "CANCELLED" else None,
                "ordered_qty": ordered,
                "received_qty": received if status != "CANCELLED" else 0,
                "po_status": status,
                "data_source": "synthetic",
                "is_synthetic": 1,
            }
        )
    purchase_orders = pd.DataFrame(po_rows)
    # ---- inject raw anomaly: receipt before order (preserved downstream) ----
    first_order = pd.to_datetime(purchase_orders.loc[0, "order_date"]).date()
    purchase_orders.loc[0, "receipt_date"] = (first_order - timedelta(days=1)).isoformat()
    purchase_orders.to_csv(OUT_DIR / "synthetic_purchase_orders.csv", index=False, lineterminator="\n")

    meta = {
        "seed": SEED,
        "raw_kaggle": str(RAW_KAGGLE.relative_to(ROOT)),
        "raw_kaggle_sha256_before": raw_before,
        "raw_kaggle_sha256_after": raw_after,
        "raw_kaggle_unmodified": raw_before == raw_after,
        "kaggle_products": len(products),
        "kaggle_store_region_combos": len(combos),
        "kaggle_date_range": [data_start.isoformat(), snapshot_date.isoformat()],
        "synthetic_suppliers": len(suppliers),
        "synthetic_warehouses": len(warehouses),
        "synthetic_inventory_rows": len(inventory),
        "synthetic_purchase_orders": len(purchase_orders),
        "injected_raw_anomalies": {
            "inventory_negative_stock": 1,
            "inventory_missing_safety_stock": 1,
            "purchase_order_receipt_before_order": 1,
        },
        "product_supplier_assignment": product_supplier,
    }
    (REPORTS_DIR / "p4_synthetic_generation_report.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    lines = [
        "# P4 — Synthetic Data Generation Report",
        "",
        f"- Seed: `{SEED}` (deterministic; re-running reproduces identical outputs)",
        f"- Raw Kaggle unmodified: `{raw_before == raw_after}`",
        f"- Raw Kaggle SHA-256: `{raw_before}`",
        f"- Kaggle products: `{len(products)}`; store x region combos: `{len(combos)}`; window: `{data_start}` .. `{snapshot_date}`",
        f"- synthetic_suppliers.csv: `{len(suppliers)}` rows",
        f"- synthetic_warehouses.csv: `{len(warehouses)}` rows",
        f"- synthetic_inventory.csv: `{len(inventory)}` rows",
        f"- synthetic_purchase_orders.csv: `{len(purchase_orders)}` rows",
        "- All synthetic rows flagged `data_source=synthetic`, `is_synthetic=1`.",
        "- Injected raw anomalies (kept, not silently deleted; handled + logged downstream):",
        "  - inventory row 1: `current_stock = -5`",
        "  - inventory row 2: `safety_stock = NaN`",
        "  - purchase_orders row 1: `receipt_date < order_date`",
        "- Synthetic attributes (supplier names/lead times/ratings, warehouse city/capacity, stock levels, POs) are NOT from Kaggle.",
    ]
    (REPORTS_DIR / "p4_synthetic_generation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in meta.items() if k != "product_supplier_assignment"}, indent=2))


if __name__ == "__main__":
    main()

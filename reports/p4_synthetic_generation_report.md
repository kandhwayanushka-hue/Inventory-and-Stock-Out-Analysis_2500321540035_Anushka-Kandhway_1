# P4 — Synthetic Data Generation Report

- Seed: `42` (deterministic; re-running reproduces identical outputs)
- Raw Kaggle unmodified: `True`
- Raw Kaggle SHA-256: `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468`
- Kaggle products: `20`; store x region combos: `20`; window: `2022-01-01` .. `2024-01-01`
- synthetic_suppliers.csv: `8` rows
- synthetic_warehouses.csv: `20` rows
- synthetic_inventory.csv: `400` rows
- synthetic_purchase_orders.csv: `72` rows
- All synthetic rows flagged `data_source=synthetic`, `is_synthetic=1`.
- Injected raw anomalies (kept, not silently deleted; handled + logged downstream):
  - inventory row 1: `current_stock = -5`
  - inventory row 2: `safety_stock = NaN`
  - purchase_orders row 1: `receipt_date < order_date`
- Synthetic attributes (supplier names/lead times/ratings, warehouse city/capacity, stock levels, POs) are NOT from Kaggle.

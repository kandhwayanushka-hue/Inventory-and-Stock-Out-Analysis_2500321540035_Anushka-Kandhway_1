# P4 / P4B — Dataset Selection, Provenance, Synthetic Data, Integration

## 1. Source dataset (Kaggle)
- **File in repo (original, untouched):** `data/raw/kaggle/retail_store_inventory.csv`
- **Original package (untouched, renamed only):** `data/raw/kaggle/archive.zip`
- **Rows:** 73,100 · **Cols:** 15 · **Date range:** 2022-01-01 .. 2024-01-01 (731 days)
- **Products:** 20 · **Stores:** 5 (S001..S005) · **Regions:** 4 · **20 store×region combos**
- **Source columns:** `Date, Store ID, Product ID, Category, Region, Inventory
  Level, Units Sold, Units Ordered, Demand Forecast, Price, Discount, Weather
  Condition, Holiday/Promotion, Competitor Pricing, Seasonality`
- **SHA-256:** `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468`
  (matches quoted value; verified before==after; see `data/raw/kaggle/SHA256SUMS`)
- **Source facts verified:** no nulls, no duplicate rows, no negative `Units
  Sold`, no negative `Inventory Level`, **360 zero-sales rows**.
- **No stable product name / per-product category / per-product price** in
  source (category & price vary per transaction). Nothing invented.
- **Kaggle dataset title/owner/licence:** title seen as *Retail Store Inventory
  and Demand Forecasting*; **owner NOT verified; LICENCE UNKNOWN / not provided
  in package; not verified offline.** Per project rule, no licence is invented;
  **original raw is NOT pushed to GitHub** (gitignored; `DOWNLOAD.md` +
  checksum instead). **User must verify Kaggle licence before redistribution.**
  *(web verification attempted; search unavailable in this environment.)*

## 2. Synthetic data (generated, NOT Kaggle)
`src/01_generate_synthetic_data.py`, **numpy `default_rng(42)`, deterministic**.
Outputs `data/synthetic/`; every row `data_source=synthetic`, `is_synthetic=1`.
- `synthetic_suppliers.csv` — 8 (`SUP001..SUP008`, `lead_time_days` 3..14, terms, rating)
- `synthetic_warehouses.csv` — 20 (`WH001..WH020`, 1:1 store×region; synthetic name/city/capacity)
- `synthetic_inventory.csv` — 400 (20 products × 20 warehouses; `current_stock`
  **calibrated** synthetic = `ADD*LT*U(0.4,3)`, integer; `on_order_qty`; raw
  informational `safety_stock`; `min/max`; product→supplier seeded; snapshot=latest Kaggle date)
- `synthetic_purchase_orders.csv` — 72 (`ORDERED/PARTIALLY_RECEIVED/RECEIVED/
  CANCELLED`, `order_date`, `expected_receipt_date`, `receipt_date`, qty)
Synthetic attributes are explicitly synthetic; **not** claimed as Kaggle data.
Raw synthetic `safety_stock` is **informational only**; safety stock is
**recomputed** `1.65*sigma_D*sqrt(LT)`.
**Injected raw anomalies** (kept; handled + logged downstream; never silently
deleted): inventory `current_stock=-5`; inventory `safety_stock=NaN`;
purchase_order `receipt_date < order_date`. (+ Kaggle 360 zero-sales kept.)

## 3. Integration (P4B) — `src/01b_integrate_data.py`
- Pre/post SHA-256 raw Kaggle; read-only inputs.
- lower_snake_case headers; type normalization; **warehouse_id (WH001..WH020)
  mapped onto sales via (store_id, region)** vs synthetic warehouses.
- Provenance kept: `data_source`, `is_synthetic`, `warehouse_is_synthetic`.
- Added documented surrogate `sale_id`.
- Combined **UNCLEANED** staging `data/raw/combined/`:
  `combined_products_uncleaned.csv` (20), `combined_warehouses_uncleaned.csv`
  (20), `combined_suppliers_uncleaned.csv` (8), `combined_sales_uncleaned.csv`
  (73,100), `combined_inventory_uncleaned.csv` (400), `combined_purchase_orders_uncleaned.csv` (72).
- **No cleaning here; no silent removal; no SQLite.** **8 FK checks PASS**
  (0 null / 0 orphan). Report `reports/p4b_integration_summary_report.md` + `.json`.
- *vs chat screenshot:* mine `combined_products` 3 cols (not inventing 5th),
  sales 20 cols (+`sale_id`); see `docs/chat_analysis.md`.

## 4. Raw vs cleaned layout
```
data/raw/kaggle/      original Kaggle zip + extracted csv (untouched) + SHA256SUMS + DOWNLOAD.md
data/raw/combined/    combined_*_uncleaned.csv  (staging; anomalies preserved)
data/synthetic/       synthetic_*.csv           (raw synthetic; read-only downstream)
data/cleaned/         cleaned_*.csv + dim_date.csv   (P6 outputs)
data/quarantine/      invalid rows (never silently deleted)
data/powerbi_exports/ Python-mirror previews (Power BI uses Oracle-view CSV exports, Import mode)
```
Nothing in `data/raw/` is ever modified.

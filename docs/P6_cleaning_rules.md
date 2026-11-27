# P6 — Data Cleaning Rules (documented; nothing silently deleted)

`src/02_clean_and_kpis.py`. Reads `data/raw/combined/*_uncleaned.csv`.
Outputs `data/cleaned/*.csv`, `data/quarantine/*.csv` (invalid rows, with rule
id), `reports/data_cleaning_log.csv`, `reports/p6_data_quality_report.md`.
**Raw + uncleaned staging are never modified.** Global: trim strings; blank/
"nan"/"None" -> NULL; lower_snake_case (already at integration); coerce numerics;
dates -> ISO `YYYY-MM-DD`; keep `data_source`/`is_synthetic`; keep zero-sales.

## products
- **P-01** product_id NOT NULL · **P-02** product_id UNIQUE. *Kept:* nothing invented.

## warehouses
- **W-01** warehouse_id NOT NULL · **W-02** warehouse_id UNIQUE.

## suppliers
- **S-01** supplier_id NOT NULL · **S-02** supplier_id UNIQUE ·
- **S-03** `lead_time_days` must be > 0 for ROP; invalid -> keep + `lead_time_days_flag=INVALID`
  (excluded from SS/ROP; logged; NOT silently used). Oracle `CHECK lead_time_days>0`.

## sales
- **SAL-01** exact duplicate row -> quarantine, keep first
- **SAL-02** invalid/unparseable sale_date -> quarantine
- **SAL-03** units_sold NULL -> quarantine
- **SAL-04** units_sold < 0 -> quarantine  (raw Kaggle has none; rule applied)
- **SAL-05** orphan product_id -> quarantine
- **SAL-06** orphan warehouse_id -> quarantine
- **SAL-07** warehouse_id NULL -> quarantine
- **SAL-08** **units_sold = 0 KEPT** (valid observed zero-sales day; counts in
  ADD denominator + sigma; drives NO_DEMAND analysis). NOT a defect.
- numeric coercion failures on units_*/price -> treated as invalid -> quarantine.

## inventory  (grain product x warehouse x snapshot)
- **INV-01** inventory_id NULL -> q · **INV-02** current_stock NULL -> q ·
- **INV-03** **current_stock < 0 -> quarantine** (invalid; the 1 injected raw
  anomaly; Oracle `CHECK current_stock>=0`; not reachable by alert rule)
- **INV-04/05/06** orphan product/warehouse/supplier -> q · **INV-07** inventory_id UNIQUE -> q
- **INV-08** raw synthetic `safety_stock` NULL **kept + flagged
  `safety_stock_source_flag=MISSING_SOURCE_VALUE`**; it is **informational only**;
  **computed safety stock = 1.65*sigma_D*sqrt(LT) recomputed from sales**;
  NOT quarantined, NOT silently imputed. (The 1 injected raw anomaly.)
- snapshot_date invalid -> quarantine.

## purchase_orders
- **PO-01** po_id NULL -> q · **PO-02** order_date invalid/NULL -> q ·
- **PO-03** **receipt_date < order_date -> quarantine** (the 1 injected raw
  anomaly; Oracle `CHECK receipt_date >= order_date`) ·
- **PO-04** ordered_qty NULL or <= 0 -> q · **PO-05** received_qty NULL or < 0 -> q ·
- **PO-06** received_qty > ordered_qty -> q · **PO-07/08/09** orphan product/
  warehouse/supplier -> q · **PO-01** po_id UNIQUE + po_number UNIQUE ·
- receipt_date NULL allowed when not yet received (ORDERED/CANCELLED).

## dim_date (generated)
- Continuous calendar from min..max sale_date (731 rows here); `date_id=YYYYMMDD`;
  day/name, day_of_week 1=Mon, is_weekend, week_of_year, month, month_name,
  month_start_date, quarter, year. `full_date` UNIQUE.

## What cleaning does NOT do
- No silent deletion; no invented values; no rounding of stored calculated
  fields; raw Kaggle licence not asserted; no synthetic flag flipping.

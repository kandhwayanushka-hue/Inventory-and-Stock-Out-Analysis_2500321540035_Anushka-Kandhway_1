# Phase 4B (P4B) — Data Integration Summary Report (Uncleaned Staging)

- **Run Timestamp (UTC):** `2026-11-27T08:54:39Z`
- **Original Kaggle File:** `data/raw/retail_store_inventory.csv` (`73,100` rows, **unmodified**)
- **Raw Kaggle SHA-256 Verified:** `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468` (Before == After: `True`)
- **Database Engine:** None at integration stage (CSV staging for Oracle SQL/PLSQL pipeline; no SQLite used)

## 1. Combined Uncleaned Output Files (`data/raw/combined/`)

| Output CSV File | Rows | Cols | Kaggle Rows (`is_synthetic=0`) | Synthetic Rows (`is_synthetic=1`) |
| :--- | ---: | ---: | ---: | ---: |
| `combined_products_uncleaned.csv` | 20 | 5 | 20 | 0 |
| `combined_warehouses_uncleaned.csv` | 20 | 8 | 0 | 20 |
| `combined_suppliers_uncleaned.csv` | 8 | 8 | 0 | 8 |
| `combined_sales_uncleaned.csv` | 73,100 | 19 | 73,100 | 0 |
| `combined_inventory_uncleaned.csv` | 400 | 15 | 0 | 400 |
| `combined_purchase_orders_uncleaned.csv` | 72 | 11 | 0 | 72 |

## 2. Foreign-Key Referential Integrity Check (`product_id`, `supplier_id`, `warehouse_id`)

| Child Table | FK Column | Parent Table | Checked Rows | Null FKs | Orphan FKs | Status |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- |
| `combined_sales_uncleaned` | `product_id` | `combined_products_uncleaned` | 73,100 | 0 | 0 | **PASS** |
| `combined_sales_uncleaned` | `warehouse_id` | `combined_warehouses_uncleaned` | 73,100 | 0 | 0 | **PASS** |
| `combined_inventory_uncleaned` | `product_id` | `combined_products_uncleaned` | 400 | 0 | 0 | **PASS** |
| `combined_inventory_uncleaned` | `warehouse_id` | `combined_warehouses_uncleaned` | 400 | 0 | 0 | **PASS** |
| `combined_inventory_uncleaned` | `supplier_id` | `combined_suppliers_uncleaned` | 400 | 0 | 0 | **PASS** |
| `combined_purchase_orders_uncleaned` | `product_id` | `combined_products_uncleaned` | 72 | 0 | 0 | **PASS** |
| `combined_purchase_orders_uncleaned` | `warehouse_id` | `combined_warehouses_uncleaned` | 72 | 0 | 0 | **PASS** |
| `combined_purchase_orders_uncleaned` | `supplier_id` | `combined_suppliers_uncleaned` | 72 | 0 | 0 | **PASS** |

## 3. Uncleaned Anomalies Preserved for Downstream Cleaning Stage

Per integration rules, no duplicates or invalid values were silently removed or altered in `data/raw/combined/`:
- **Negative stock records (`current_stock < 0`):** `1` preserved
- **Missing `safety_stock` (`NaN`):** `1` preserved
- **Invalid PO dates (`receipt_date < order_date`):** `1` preserved
- **Zero-sales transactions (`units_sold == 0`):** `360` preserved

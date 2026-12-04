# Raw dataset source & licence

## This project's actual raw Kaggle source
- **File:** `data/raw/kaggle/retail_store_inventory.csv`
- **Original package (untouched, renamed only):** `data/raw/kaggle/archive.zip`
- **Rows × cols:** 73,100 × 15 · **delimiter** `,` · UTF-8 · ISO dates `YYYY-MM-DD`
- **Date range:** 2022-01-01 .. 2024-01-01 (731 days) · **20 products** · **5 stores × 4 regions = 20 combos**
- **SHA-256:** `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468` (`data/raw/kaggle/SHA256SUMS`; verified before==after; **original never modified**)
- **Source facts:** no nulls, no duplicate rows, no negative `Units Sold`, no negative `Inventory Level`, **360 zero-sales rows**; **no stable per-product `PRODUCT_NAME` / per-product `CATEGORY` / per-product `UNIT_PRICE>0`** (category & price are transaction-level).
- **Download:** `data/raw/kaggle/DOWNLOAD.md`. 

## Licence (honest)
- **`retail_store_inventory.csv` licence: UNKNOWN / not provided in the package; NOT verified; NOT invented.** **Not redistributed in git** (`.gitignore` + checksum + download note). **Verify the Kaggle page + `LICENSE` before any redistribution.**
- **SRS FR01** accepts `data/raw/Retail_Transaction_Dataset.csv` **or verified equivalent** — my file is the verified equivalent used. **Which exact Kaggle + `LICENSE`?** unresolved (see `docs/reconciliation_srs_v2.md`).

## SEPARATE Kaggle dataset (not my source)
`docs/originals/supply-chain-data-set-metadata.json` = Kaggle **"supply chain data set"** (`shivaiyer129`, **CDLA-Sharing-1.0**, `.xlsx`, `…/datasets/shivaiyer129/supply-chain-data-set`). **Different dataset; licence NOT transferred to my `retail_store_inventory.csv`.**

## Expected schema
`config/expected_schema.json`. Provenance `data_source`/`is_synthetic`; raw preserved; nothing silently deleted.

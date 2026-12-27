# Analysis of the provided ChatGPT + Gemini chats

This repository was built by analysing the supplied transcripts (ChatGPT / Gemini /
Claude cross-review style). Below is what the chats establish, what conflicts
were found and resolved, what was already produced there vs. found on disk, and
what is honestly verified in THIS repository.

## 1. Project being described

- **Name:** Inventory and Stock-Out Analysis.
- **Type:** End-to-end data analytics; **B.Tech 2nd-year** project.
- **Domain:** Operations / IT / Supply Chain.
- **Objective:** analyse inventory + sales, identify stock-out risk, compute
  reorder points, generate stock alerts, build an interactive Power BI dashboard.
- **Mandatory stack:** Python (Pandas/NumPy/Matplotlib/Seaborn) + **Oracle SQL &
  PL/SQL** + Power BI + GitHub. **SQLite is explicitly forbidden.**

## 2. Master context (found in target folder `project_context.md`)

Hybrid dataset; preserve originals; mark synthetic; **fixed random seed**;
raw/cleaned separated; document licences; handle negative stock, missing values,
zero-sales; don't silently delete; consistent column names; PK/FK/constraints;
don't substitute SQLite; never fabricate test results; test before marking
complete; consistent calcs across Python/SQL/Power BI; beginner-friendly;
**manually verify reorder points for 10 products**; required outputs list;
**typo found + corrected in the original line**: `ROP = Average Daily Demand A-
Lead Time + Safety Stock` -> `ROP = (Average Daily Demand * Lead Time) + Safety
Stock [ROP = ADD * LT + SS]`. Nothing else in the user's file was changed.

## 3. Phase roadmap extracted (P1â€“P18)

| Phase | Content |
|---|---|
| P1 | Problem definition |
| P2 | Project synopsis |
| P3 | SRS (finalized `SRS_Final_v2`, single source of truth) |
| P4 | Dataset selection (Kaggle + synthetic), fixed seed, provenance |
| P4B | Data integration -> combined `*_uncleaned.csv` (no silent removal) |
| P5 | (implied) raw/synthetic generation + provenance |
| P6 | Cleaning, data-quality report, quarantine, cleaning rules; outputs `data/cleaned/` |
| P7 | Database design + ER/Mermaid + normalization + Oracle considerations |
| P8 | Oracle DDL, constraints, sequences, loading, verification |
| P9 | SQL analysis, ADD/SS/ROP, Oracle views, PL/SQL stock-alert procedure, manual ROP check (10) |
| P10 | Integration + validation; test cases; nothing PASS without evidence |
| P11 | **Skipped** (Streamlit) |
| P12 | Power BI dashboard (4 pages, DAX, relationships, slicers) |
| P13 | Dashboard PDF + deployment (PBIX, PDF, publish; gateway note) |
| P14 | **Skipped** (Excel) |
| P15 | Testing + test results; **NOT EXECUTED** without evidence |
| P16 | Documentation + README + data dictionary + user guide |
| P17 | GitHub repo + demo; no secrets; don't upload licence-restricted raw |
| P18 | Final audit (COMPLETE / INCOMPLETE / NOT APPLICABLE) |

P10/P15-P18 numbering in chats is noted as "proposed workflow", not verified
instructor prompts.

## 4. KEY DECISIONS locked in the chats (applied here verbatim)

1. **Safety stock:** `SS = Z * sigma_D * sqrt(LT)`; **Z = 1.65** (fixed);
   **sample sigma** (Python `ddof=1`, Oracle `STDDEV_SAMP`, Power BI `STDEV.S`);
   LT = assigned supplier `lead_time_days`; **fixed-lead-time** assumption -
   lead-time variability is NOT modelled inside SS (analysed separately);
   **no intermediate rounding; store ADD/SS/ROP to >= 4 dp; round only for display**;
   handle **N < 2** explicitly (sample sigma can't be computed ->
   `sigma_status=INSUFFICIENT_DATA`, sigma treated as 0 -> SS=0).
2. **Reorder point:** `ROP = ADD * LT + SS`. `ADD = total_units_sold / observed_days`;
   observed days = days with a sales record; **zero-sales days included in
   denominator**; per product x warehouse grain.
3. **Alert precedence + EXACT labels:** `ADD = 0 -> NO_DEMAND` (informational);
   `ADD>0 & current_stock=0 -> CRITICAL_ZERO_STOCK`;
   `ADD>0 & current_stock <= ROP -> WARNING_BELOW_ROP`; else `HEALTHY`.
   (Rejected alternatives `CRITICAL/HIGH/INFO`, `CRITICAL_ZERO_STOCK/
   WARNING_BELOW_ROP`, zero-demand-as-critical.)
4. **Data quality:** raw originals preserved; **quarantine + log; never silently
   delete**; provenance `data_source`/`is_synthetic`(+`warehouse_is_synthetic`);
   deterministic synthetic assignment **seed 42**; invalid raw anomalies injected
   then caught (1 negative stock, 1 missing `safety_stock`, 1 `receipt_date <
   order_date`, 360 zero-sales KEPT).
5. **DB:** Oracle; consistent snake_case names; **ADD is Oracle-reserved ->
   `avg_daily_demand`**; naming-drift flagged (`lead_time_days` vs
   `contract_lead_time_days`, `on_order_qty`); **DIM_DATE** included; no invented
   columns.
6. **Power BI:** **cleaned CSV exports from Oracle views, Import mode; snapshot/
   import workflow; NOT live Oracle; no gateway;** don't claim published link
   until deployed.
7. **Deliverables:** keep instructor's required list; **one consistent final
   checklist; AC consistent; do not arbitrarily cut to 20**; don't invent
   results/links/test outcomes; don't claim SQL executed.
8. **Synthetic layer (from Claude/Gemini blueprint):** suppliers, warehouses,
   inventory, purchase orders; `project_context.md`; warehouse map via
   (store_id, region); folder `data/raw`, `data/raw/combined`, `data/synthetic`,
   `data/cleaned`, `data/quarantine`; `src/`, `sql/`, `docs/`, `reports/`.

## 5. Contradictions / gaps identified in chats AND resolution applied

- **Safety-stock formula drift** (simple `Z*sigma*sqrt(LT)` vs combined
  demand+lead-time variability `Z*sqrt(LT*sd_D^2 + ADD^2*sd_LT^2)`; buffer-days
  `ADD*SafetyDays`; "e.g."; sample vs population sigma; Z 1.65 vs 1.645):
  **LOCKED `SS=1.65*sigma_D*sqrt(LT)`, sample sigma, fixed LT.**
- **Alert label drift** (`CRITICAL_ZERO_STOCK/WARNING_BELOW_ROP` vs
  `CRITICAL/HIGH/INFO`; zero-demand counting as critical; zero-stock-with-zero-
  demand false alarm): **locked 4-label precedence, NO_DEMAND first.**
- **Power BI source drift** ("cleaned CSVs / Oracle views"; live Oracle vs CSV;
  gateway question): **locked CSV exports from Oracle views, Import mode.**
- **Schema/field drift** (table/column renames `lead_time_days` vs
  `contract_lead_time_days`, `on_order_qty`, `safety_stock`, warehouse
  assignment on Kaggle rows, quarantine vs "no silent deletion", 20 vs 27-28
  artifact count, `ADD` reserved word): **consistent naming + quarantine +
  single checklist + `avg_daily_demand`.**
- **Precision/edge cases** (4-dp storage, N<2 sigma, `recommended_order_qty`
  rule, DIM_DATE, verifiable acceptance criteria, real timestamps/commits,
  `MINUS` checks, original SRS typo `ROP ... A- Lead Time`, `STDDEV_SAMP` vs
  `STDEV.S` parity, "fewer than 2 lead-time records"): **applied; `DIM_DATE`;
  `recommended_order_qty` folded into replenishment quantity = max(0, ROP -
  current_stock + safety... ) -> here `needs_replenishment` + suggested qty in
  docs; N<2 handled.**
- **Unresolved-in-source items we did NOT silently fix:** Kaggle **product name /
  stable per-product category / per-product price do not exist** in the source;
  **Kaggle licence not stated + not verifiable offline**; exact column counts in
  the chat screenshots don't all match my rebuilt outputs (see section 6).
  These are documented, not invented.

## 6. What chats CLAIM produced vs. what is ACTUALLY on disk + THIS repo

**On disk before I started (target folder):**
- `project_context.md` (master context, with the `A-` typo - now corrected)
- `data_raw/archive (6).zip` -> renamed/moved `data/raw/kaggle/archive.zip`
- raw extracted `retail_store_inventory.csv`
- **empty** nested placeholders `src/src/01_generate_data.py`,
  `src/src/src/01b_integrate_data.py`, `src/src/src/src/02_clean_and_kpis.py`
  (0 bytes) + empty nested dirs -> **removed; real scripts written**
- remote GitHub repo had **only `README.md`** (title line)

**Claims in chats that I re-derived + VERIFIED independently in this repo:**
- Kaggle `retail_store_inventory.csv`: **73,100 rows, 15 cols, no nulls, no
  duplicate rows, no negative `units_sold`, no negative `Inventory Level`,
  360 zero-sales rows, 20 products, 5 stores x 4 regions = 20 combos,
  dates 2022-01-01..2024-01-01**. 
- **SHA-256 `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468`**
  matches the chat-quoted hash; original file byte-identical before/after.
- Chat `P4B` numbers reproduced by my rebuilt pipeline: **8 FK checks PASS,
  0 null/orphan FKs, anomalies 1 negative stock + 1 missing safety_stock + 1
  invalid PO date + 360 zero-sales, no SQLite, CSV staging.**
- Synthetic counts reproduced: **20 warehouses, 8 suppliers, 400 inventory,
  72 purchase orders, seed 42, provenance flags.**

**Discrepancies vs chat screenshots (kept honest, not chasing unseen text):**
- `combined_products_uncleaned.csv`: chat says 20x5; mine **20x3** (no invented
  name/category/price per product).
- `combined_sales_uncleaned.csv`: chat says 73,100x19; mine **73,100x20** (added
  documented `sale_id` surrogate).
- `combined_inventory_uncleaned.csv`: chat says 400x15; mine **399 after cleaning
  / 14 raw**; counts differ from screenshot.
- `combined_purchase_orders_uncleaned.csv`: chat says 72x11; mine 72x13.
- artifact-count drift noted in chats (20 vs 27-28) -> single checklist in
  `docs/P18_final_audit.md`.
- The user's run had produced P4B/P6 artifacts inside ChatGPT/Gemini; **none of
  those generated files were on this disk**, so I rebuilt everything from raw
  Kaggle + locked decisions with my own executed pipeline + real evidence.

## 7. Honesty boundaries in this rebuild

- **Kaggle licence: UNKNOWN** (not in source package; not verified offline; not
  invented). **No claim to redistribute raw Kaggle**; raw kept on disk +
  gitignored; `SHA256SUMS` + `DOWNLOAD.md` provided. Verify licence before
  publishing raw.
- **Oracle NOT executed** here (no Oracle client/server; Docker daemon down):
  SQL is provided + carefully authored; statuses **NOT EXECUTED**; no claimed
  test PASS. Run in Oracle SQL Developer; then P10/P15.
- **Power BI NOT built here** (no Power BI Desktop / account; cannot create a
  real `.pbix` or published link or PDF): full build instructions + DAX +
  exported-CSV mirror provided; `.pbix`/link/PDF are **INCOMPLETE**, not faked.
- **Python IS executed**: pipeline runs end-to-end; **35 unit tests pass**;
  real numbers in `reports/`. NOT a claim of Oracle/Power BI execution.

## Update: originals now added
The user provided real artifacts; added verbatim to docs/originals/ (SRS v1, **SRS_Final_v2**, SRS review pdf/docx, P7 review docx, real P7, real data dictionary, real P4B report, supply-chain-data-set-metadata.json). My earlier P3_SRS_Final_v2/P7/data_dictionary/p4b remain **reconstructed**; originals take precedence; **not identical.** Reconciliation + conflicts + Kaggle status in docs/reconciliation_srs_v2.md. Note supply-chain-data-set-metadata.json = **different Kaggle dataset**, **CDLA-Sharing-1.0**, creator shiva iyer; NOT transferring to my etail_store_inventory.csv.

## Update (2026-12-27, later): supplied PBIP converted to PBIX
The user later supplied the notebook, dashboard PDF, visuals zip and editable PBIP
(all preserved in `docs/originals/`). The supplied PBIP was converted to
`powerbi/inventory_stockout_dashboard.pbix` in Power BI Desktop 2.161.851.0
(2026-12-27): 6 tables, 12 supplied KPI measures (values match cleaned CSVs/Python),
9 user-defined + 5 Desktop auto date/time relationships, 1 blank report page;
report visuals/ROP-alert DAX/screenshots/publish are still not built
(`reports/pbix_conversion_report.md`). The "Power BI NOT built here" note above
describes the earlier pre-supplied-artifact state.

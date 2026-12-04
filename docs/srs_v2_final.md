# P3 — Software Requirements Specification (SRS) — Final v2

**Project:** Inventory and Stock-Out Analysis · **Type:** B.Tech 2nd-year data analytics
**Stack:** Python (Pandas/NumPy/Matplotlib/Seaborn), **Oracle SQL & PL/SQL**, Power BI, GitHub
**Status:** reconstructed in-repo `SRS_Final_v2`; **not instructor-approved**; verify against
your official template. Single source of truth for P4 onward. No invented results.

> **Provenance note.** The supplied chats say a `SRS_Final_v2.docx/.pdf` was produced after a
> Claude review. Those exact files were not on disk; this document reconstructs a complete,
> internally-consistent SRS applying every locked decision + contradiction resolution from
> `docs/chat_analysis.md`. Filename `SRS_Final_v2` kept.

---

## Revision summary (what changed vs earlier drafts / chat review)
1. **Safety stock locked:** `SS = Z*sigma_D*sqrt(LT)`, **Z=1.65**, **sample sigma**
   (`STDDEV_SAMP`/ddof=1/`STDEV.S`), zero-sales days included, **N<2 ->
   INSUFFICIENT_DATA -> sigma=0 -> SS=0**, fixed-LT (lead-time variability not in
   SS; analysed separately), `LT=lead_time_days`, **no intermediate rounding,
   store >=4 dp, round only for display**, removed alternatives (combined
   demand+LT-variability, buffer-days, `Z=1.645`, population sigma).
2. **ROP locked:** `ROP = ADD*LT + SS`; `ADD = total_units_sold/observed_days`;
   zero-sales days counted; per product×warehouse grain; **fixed the original
   typo `ROP = Average Daily Demand A- Lead Time + Safety Stock`**.
3. **Alert logic locked + exact labels:** precedence `ADD=0 -> NO_DEMAND`;
   `ADD>0 & stock=0 -> CRITICAL_ZERO_STOCK`; `ADD>0 & stock<=ROP ->
   WARNING_BELOW_ROP`; else `HEALTHY`. Removed conflicting `CRITICAL/HIGH/INFO`,
   `CRITICAL_ZERO_STOCK/WARNING_BELOW_ROP`, zero-demand-as-critical; boundary
   `stock=ROP` included in warning. `NO_DEMAND` informational.
4. **Schema/field drift fixed:** consistent `lower_snake_case`; `lead_time_days`
   (not `contract_lead_time_days`); `on_order_qty`; `current_stock`;
   `safety_stock` (raw synthetic, informational) vs computed `safety_stock` in
   views; `avg_daily_demand` (**`ADD` is Oracle-reserved**); `sigma_d`;
   `reorder_point`; `stock_cover_days`; `sales`/`inventory`/`purchase_orders`;
   provenance `data_source`/`is_synthetic`/`warehouse_is_synthetic`; no invented
   columns; documented `sale_id` surrogate; raw synthetic safety_stock NULL not
   fabricated.
5. **Data quality:** raw preserved; **quarantine + log; never silently delete**;
   documented cleaning rules; seed **42**; synthetic `data_source`; injected raw
   anomalies caught (1 negative stock, 1 missing `safety_stock`, 1 `receipt_date
   < order_date`, 360 zero-sales kept); **Oracle CHECK + P6** enforce.
6. **DIM_DATE** added (sales date analysis); **Power BI source locked**:
   cleaned CSV exports from **Oracle views, Import mode**, snapshot/import,
   **not live Oracle, no gateway, no claimed published link**.
7. **Acceptance criteria** made verifiable + consistent with a **single final
   checklist**; no arbitrary artifact count; **nothing claimed PASS/executed
   without evidence**; real timestamps; `MINUS` checks; quarantine; commit hash
   noted as run metadata (not fabricated).
8. **No SQLite** anywhere; Oracle SQL/PL/SQL. Original Kaggle raw not modified;
   licence **UNKNOWN** not invented; P11/P14 skipped.

## 1. Introduction
1.1 Purpose. 1.2 Scope (see P1). 1.3 Definitions: ADD, sigma_D, LT, SS, ROP,
stock-out, stock cover, NO_DEMAND, synthetic, quarantine, provenance, grain.

## 2. Overall description
End-to-end pipeline `src/01…03` -> Oracle `sql/01…08` -> Power BI; hybrid data;
reproducible (seed 42); beginner-friendly; no production auto-ordering.

## 3. Functional requirements (FR)
- **FR-01** Ingest Kaggle sales/product CSV; preserve original; verify SHA-256.
- **FR-02** Generate synthetic suppliers/warehouses/inventory/POs; seed 42; provenance.
- **FR-03** Normalize header case/types; map warehouse via (store_id, region).
- **FR-04** Combined **uncleaned** staging; preserve anomalies; 8 FK checks; no SQLite.
- **FR-05** P6 documented cleaning; quarantine; cleaning log; data-quality report.
- **FR-06** Oracle schema (8 tables; PK/FK/UNIQUE/CHECK; NOT NULL; `dim_date`).
- **FR-07** Load cleaned CSVs; order parents→children; verification queries; MINUS.
- **FR-08** Compute total products, total inventory, total sales, product-wise,
  daily/monthly trends, **ADD**, current stock by product, supplier lead times,
  products below ROP, zero-stock, replenishment, highest/lowest demand,
  stock cover, lead-time variation, PO status. (`sql/06…07`)
- **FR-09** **SS=1.65*sigma_D*sqrt(LT)** sample sigma N<2 handled; **ROP=ADD*LT+SS**;
  no intermediate rounding; 4-dp display; ADD=0 NO_DEMAND.
- **FR-10** **Alerts** locked precedence + exact labels; **PL/SQL
  `sp_generate_stock_alerts`**; `stock_alerts`; exception handling; idempotent run.
- **FR-11** Oracle views for analysis + **Power BI**; consistent names.
- **FR-12** Python analysis + Matplotlib/Seaborn charts + KPI summary; **same
  formulas**; `src/inventory_calc.py`.
- **FR-13** **Manual ROP verification for 10 products** (`docs/rop_manual_verification_10_skus.md`).
- **FR-14** **Power BI dashboard** 4 pages (Inventory Overview, Sales Analysis,
  Stock-Out Analysis, Supplier Analysis); KPIs; relationships; DAX; slicers;
  conditional formatting; Import mode; PDF export; publish-if-account.
- **FR-15** Testing (functional/data/db/FK/Python/Oracle parity/alerts/edge/
  Power BI); honest NOT EXECUTED; `reports/p15_testing`.
- **FR-16** Documentation README/data dictionary/user guide/ER; P16.
- **FR-17** GitHub repo; README; .gitignore; no secrets; no licence-restricted
  raw; reproducible; demo; P17. No invented URL.

## 4. Non-functional requirements
Correctness/consistency (Python==Oracle==DAX); reproducibility; traceability;
data quality; **honesty (no fabricated results/links/licence/test PASS)**;
security (no credentials in repo); usability (student-friendly); portability
(Oracle); performance (indexes on FKs; reasonable grain); no SQLite.

## 5. Data requirements
Per `docs/data_dictionary.md`. Original raw Kaggle (verified facts + sha256 +
licence UNKNOWN); synthetic seed-42; combined uncleaned; cleaned; quarantine;
provenance; 4-dp; sample sigma; Oracle types; `dim_date`. **No invented data.**

## 6. Acceptance criteria (AC) — verifiable + single consistent checklist
- **AC-PIPE-01** raw Kaggle byte-identical (sha256 before==after).
- **AC-PIPE-02** reproducible seed-42 synthetic; provenance flags.
- **AC-PIPE-03** 6 combined `*_uncleaned`; no silent deletion; anomalies preserved.
- **AC-PIPE-04** 8 FK checks PASS; quarantine + log; cleaned outputs.
- **AC-DB-01** Oracle (not SQLite) 8 tables; PK/FK/UNIQUE/CHECK; `dim_date`; order; verify.
- **AC-CALC-01** SS=1.65*sigma_D*sqrt(LT); sample sigma; N<2; no intermediate rounding; 4-dp display.
- **AC-CALC-02** ROP=ADD*LT+SS; ADD def; grain; stock cover; ADD=0.
- **AC-ALERT-01** exact precedence + 4 labels; boundary `<=`.
- **AC-SQL-01** `06` queries; `07` views; `08` PL/SQL; exception handling.
- **AC-PBI-01** Import mode CSV-from-Oracle-views; 4 pages; DAX; relationships; no fake link; PBIX+PDF produced by user in Power BI.
- **AC-TEST-01** no fabricated PASS; NOT EXECUTED honest; real evidence.
- **AC-DOC-01** README + data dictionary + ER + decisions + licence honesty.
- **AC-GIT-01** GitHub; no secrets; structure; **one final checklist**; **not
  arbitrarily reduced**; instructor deliverables retained; honest final audit.
Full checklist: `docs/P18_final_audit.md`.

## 7. Constraints
Oracle SQL/PL/SQL (no SQLite); 2nd-year scope; raw preserved; synthetic marked;
no invented results/licence/links; Power BI Import snapshot; fixed seed; no silent deletion.

## 8. Assumptions & open items honestly NOT fixed
- Fixed-LT inside SS; lead-time variability analysed not modelled.
- observed-days denominator; zero-sales counted; NO_DEMAND when ADD=0.
- `recommended_order_qty = MAX(0, CEIL(ROP - current_stock))` suggestion; no auto-ordering.
- **Kaggle licence UNKNOWN**; verify before redistribution; raw not pushed.
- **Oracle + Power BI execution NOT performed in build env** (status NOT EXECUTED).
- Source has no per-product name/category/price; category/price transaction-level.
- Remaining instructor-specific deliverables (AC list, template) to reconcile with official SRS.

---
## NOTE
This is a **copy** of my reconstructed docs/P3_SRS_Final_v2.md under the SRS-v2
name for the project checklist. **The authoritative original is
docs/originals/software_requirements_specification_srs_v2_0_inventory_and_stock_out_analysis_system.md.**
Not identical; reconciliation docs/reconciliation_srs_v2.md. Not instructor-approved.

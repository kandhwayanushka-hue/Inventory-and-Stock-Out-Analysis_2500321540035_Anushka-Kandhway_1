# P2 — Project Synopsis

*Reconstructed; verify against instructor's official synopsis template.*

**Project title:** Inventory and Stock-Out Analysis
**Type:** End-to-end data analytics · **Academic:** B.Tech 2nd year
**Stack:** Python (Pandas, NumPy, Matplotlib, Seaborn), **Oracle SQL & PL/SQL**, **Power BI**, GitHub

## Summary
The project builds a reproducible analytics pipeline that merges a real Kaggle
retail sales dataset with deterministic synthetic supply-chain data (suppliers,
warehouses, inventory snapshots, purchase orders; seed 42; provenance-tagged).
Raw data is preserved; cleaning is documented; invalid rows are quarantined.
The data is loaded into a normalized Oracle schema; reorder-point and stock-out
logic is implemented identically in Python, Oracle views, PL/SQL, and Power BI
DAX; results are presented in a 4-page Power BI dashboard with testing,
documentation, and a GitHub repo.

## Dataset strategy
1. **Kaggle** `retail_store_inventory.csv` (73,100 rows; sales/product; original
   untouched; SHA-256 `c7b6019887d85e6bb311a76da72560463e6bf269bfadbe4b326fbff3b1000468`;
   **licence UNKNOWN / not provided + not verified - do not redistribute raw**).
2. **Synthetic** Python-generated supplier/warehouse/inventory/PO data (seed 42).

## Key formulas
`ADD`, `sigma_D` (sample), `SS = 1.65*sigma_D*sqrt(LT)`, `ROP = ADD*LT + SS`,
`stock_cover_days`; alert precedence with exact labels (`docs/project_decisions.md`).

## Deliverables
P1 statement, P2 synopsis, P3 SRS, datasets + synthetic generator, data
dictionary, cleaning scripts + data-quality report + quarantine, ER/Mermaid,
Oracle DDL + load + queries + views + PL/SQL, analysis + charts + KPIs, manual
ROP check (10), Power BI PBIX + PDF, insights, testing, README, GitHub repo.
See `docs/P18_final_audit.md` for honest COMPLETE/INCOMPLETE status.

## Methodology
Reproducible pipeline (`docs/project_decisions.md`); honest reporting (no
fabricated results; NOT EXECUTED where not run; no invented licences/links).

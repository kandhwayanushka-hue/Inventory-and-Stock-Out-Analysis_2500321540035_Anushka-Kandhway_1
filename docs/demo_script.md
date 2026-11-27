# 3–5 minute project demonstration script (template)

Speak from ACTUAL outputs only; no invented numbers/links. Adjust to real KPIs
in `reports/python_kpi_summary.json` / your Oracle + Power BI output.

1. **Problem (30s):** stock-outs vs overstock; no single view; reorder + alerts.
2. **Data (45s):** Kaggle `retail_store_inventory.csv` 73,100 rows verified
   sha256 + synthetic seed-42 supply chain; provenance; raw preserved; no
   silent deletion; licence honesty. Show `reports/p4b_*`, `p6_*`.
3. **Python (45s):** `src/01…03`; reproducible; cleaned + quarantine; 35 tests;
   KPIs; charts `reports/charts`. 
4. **Oracle (60s):** `sql/01…08`; normalized + `dim_date`; PK/FK/CHECK; ADD/SS/
   ROP; views; **PL/SQL `sp_generate_stock_alerts`** + exact labels; verify.
   (Run live if Oracle available; else mark NOT EXECUTED.)
5. **Power BI (60s):** 4 pages; KPIs; trends; stock-out; supplier; DAX parity;
   Import CSV-from-Oracle-views. (Show real dashboard; no claimed link.)
6. **Wrap (30s):** locked formulas + alerts; testing honesty; limitations;
   `docs/P18_final_audit.md`; GitHub repo; future scope.

**Do not claim** Oracle/Power BI execution, a published link, PBIX/PDF, demo
video, or any number not actually produced.

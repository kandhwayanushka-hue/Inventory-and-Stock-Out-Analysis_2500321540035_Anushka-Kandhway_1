# 3–5 minute project demonstration script (template)

> Two shorter user-supplied presentation-style demo videos are already included
> in `media/` (1:10 repo walkthrough, 0:42 dashboard walkthrough; slide-style,
> no audio, not screen recordings; `media/README.md`) and hosted on Google Drive
> (links verified; `media/demo_video_link.txt`). This script remains a template
> for a longer live walkthrough.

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
5. **Power BI (60s):** show what actually exists: the converted PBIX
   `powerbi/inventory_stockout_dashboard.pbix` (supplied 6 tables + 12 KPI
   measures, 1 blank page, data embedded) and the separately supplied dashboard
   PDF/visuals. The 4-page report, ROP/alert DAX, PBIX screenshots and publish are
   still to be built — do not present the blank PBIX page as a finished 4-page
   dashboard.
6. **Wrap (30s):** locked formulas + alerts; testing honesty; limitations;
   `docs/P18_final_audit.md`; GitHub repo; future scope.

**Do not claim** a published Power BI link or hosted PBIX, a built 4-page PBIX
dashboard, PBIX dashboard screenshots, PDF exported from the PBIX, that the
slide-style demo videos in `media/` (also hosted on Google Drive via the
user-supplied links in `media/demo_video_link.txt`) are screen recordings of
Power BI Desktop or the PBIX, per-machine Oracle sign-off, or any number not
actually produced.

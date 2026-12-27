# notebooks/

- **`exploratory_analysis.ipynb`** — executed working copy of the user-supplied
  `Inventory_Analysis_Dashboard_Full.ipynb` (SRS §11 notebook slot). The original
  is preserved verbatim at `docs/originals/Inventory_Analysis_Dashboard_Full.ipynb`.
  Only the CSV path resolution was adapted so the notebook locates `data/cleaned/`
  when Jupyter starts from the repo root or `notebooks/`; the analytical code is
  unchanged. It reads `cleaned_sales.csv`, `cleaned_inventory.csv`,
  `cleaned_warehouses.csv`, `cleaned_products.csv`, `cleaned_purchase_orders.csv`,
  and `dim_date.csv`. Executed 2026-12-27: **9/9 code cells, 6 embedded figures,
  0 errors**; evidence `reports/notebook_validation.md` +
  `reports/notebook_validation.json`.
- **`Inventory_Analysis_Notebook_Full.pdf`** — user-supplied 2-page notebook PDF
  export; verified KPIs/row counts match the executed notebook and cleaned CSVs.

Run from the repo root (`jupyter notebook notebooks/exploratory_analysis.ipynb`)
or open the notebook in Jupyter/VS Code. It is optional: the reproducible pipeline
remains the source of truth: `src/01_generate_synthetic_data.py ->
01b_integrate_data.py -> 02_clean_and_kpis.py -> 03_analysis_and_charts.py`.
Requires `pandas`, `matplotlib` from `requirements.txt`; the notebook did **not**
include ROP/safety-stock calculations or Power BI content.

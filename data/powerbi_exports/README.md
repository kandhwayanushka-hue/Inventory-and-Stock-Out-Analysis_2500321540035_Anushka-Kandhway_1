# Power BI exports (Python mirror)

Locked rule: **Power BI uses cleaned CSV exports generated from Oracle views, Import mode** (snapshot/import workflow - NOT a live Oracle connection; no gateway).
These CSVs are produced by `src/03_analysis_and_charts.py` as a PYTHON MIRROR with the exact column names of the Oracle views in `sql/07_create_views.sql`. For the official flow, export from Oracle (`sql/07_create_views.sql`) instead of using these previews.

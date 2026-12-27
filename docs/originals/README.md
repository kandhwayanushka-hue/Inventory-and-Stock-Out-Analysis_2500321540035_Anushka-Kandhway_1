# docs/originals/ — your provided artifacts (added verbatim; original filenames)

Copied from `C:\Users\ADMIN\Downloads`. Not modified. No secrets.

1. `software_requirements_specification_srs.md` — SRS v1.0
2. `software_requirements_specification_srs_v2_0_inventory_and_stock_out_analysis_system.md` — **SRS v2.0 Finalized Baseline `SRS_Final_v2`**
3. `SRS Review Inventory and Stock-Out Analysis System.pdf` — review
4. `SRS Review Inventory and Stock-Out Analysis System.docx` — review
5. `Oracle Database Design Review (P7) Inventory and Stock-Out Analysis.docx` — P7 review
6. `p7_database_design_and_er_diagram.md` — P7 design + Mermaid ER
7. `data_dictionary_inventory_and_stock_out_analysis_system.md` — data dictionary
8. `reports_p4b_integration_summary_report.md` — your P4B report
9. `supply-chain-data-set-metadata.json` — Kaggle **"supply chain data set"** metadata (Croissant): **`license = Community Data License Agreement - Sharing - Version 1.0 (CDLA-Sharing-1.0)`, creator shiva iyer / shivaiyer129, `.xlsx`, NOT my `retail_store_inventory.csv`.**
10. `Inventory_Analysis_Dashboard_Full.ipynb` — user-supplied unexecuted dashboard notebook (18 cells; 6 CSVs; 6 chart cells + KPI/table cells). **Original preserved verbatim.** Working executed copy: `notebooks/exploratory_analysis.ipynb` (paths adapted only). SHA-256 `16a735096f33bd163d556057507869c7f99043598448a148498d194871c8aeee`.
11. `Inventory_Analysis_Dashboard_Updated.pdf` — user-supplied **Power BI dashboard PDF** (3 pages; PDF producer ReportLab). Working copy at SRS-requested path: `powerbi/detailed_dashboard_export.pdf`. KPI/PO text verified against cleaned CSVs. SHA-256 `6b500a3a52c16e32b52bf9fc4f17fb4322363e25d7e0fb3ba1c0cde7f45f2d52`.
12. `Inventory_Dashboard_Visuals_Full.zip` — user-supplied zip with **11 static PNG visuals** (7 charts + 4 KPI cards; 180 DPI metadata), extracted verbatim to `powerbi/visuals/`. **Not Power BI screenshots.** SHA-256 `1df99a9545692f35095b5f3d10384b872324b3c7fd1273b68e088915fed5ab9c`.
13. `Inventory_Analysis_Notebook_Full.pdf` — user-supplied 2-page notebook PDF export; copied verbatim to `notebooks/Inventory_Analysis_Notebook_Full.pdf`. Matches executed notebook outputs. SHA-256 `38215dd214981647bdd2d48a9faf872ddedaf47acf3170bed58936ea49dfb6bc`.
14. `Inventory_analysis_dashboard_PBIP.zip` — user-supplied **editable Power BI Project (PBIP)** archive (22 files, 8,419,453 bytes uncompressed): `.pbip` entry, 1 blank report page (`Inventory Overview`), TMDL semantic model (6 tables, 9 relationships, 12 KPI measures), and 6 CSVs in `Data/` that are SHA-256 identical to `data/cleaned/`. Extracted verbatim to `powerbi/Inventory_analysis_dashboard/` (flattened one level). **Not a `.pbix`**, one blank page. As supplied it did not open in Power BI Desktop 2.161.851.0 (`Missing required artifact 'model.bim'`); a temporary normalized working copy was loaded/refreshed and saved as `powerbi/inventory_stockout_dashboard.pbix` on 2026-12-27 (`reports/pbix_conversion_report.md`). SHA-256 `bb94ace2557b3b8c06d2035034eb17f96bd6a80461b1e0563ed8b41657fd0b69`.
15. `Inventory_Stockout_Analysis_Repo_Demo.mp4` — user-supplied **demo video**
    (presentation/slide-style walkthrough, not a screen recording; 00:01:09.97,
    1280×720, 30 fps, H.264, no audio; 484,377 bytes). Copied verbatim to
    `media/Inventory_Stockout_Analysis_Repo_Demo.mp4`. SHA-256
    `00e78d3b36e1c89046db2202e1e433e1cd95f4234178a2d3edca6c77f974f9a3`.
16. `Inventory_Analysis_Dashboard_Demo.mp4` — user-supplied **demo video**
    (presentation/slide-style dashboard walkthrough, not a screen recording;
    00:00:42.00, 1280×720, 25 fps, H.264, no audio; 291,654 bytes). Copied
    verbatim to `media/Inventory_Analysis_Dashboard_Demo.mp4`. SHA-256
    `fb80cbd7f9684f47a9e1acac58b12e11eee99bc5a695e8a51af97096d3e118ac`.

**2026-12-27 additions (10–16):** supplied by the user after the earlier 9 originals;
originals are unchanged (hashes above). Added to working locations:
`notebooks/exploratory_analysis.ipynb`, `notebooks/Inventory_Analysis_Notebook_Full.pdf`,
`powerbi/detailed_dashboard_export.pdf`, `powerbi/visuals/*.png`,
`powerbi/Inventory_analysis_dashboard/`, `media/Inventory_Stockout_Analysis_Repo_Demo.mp4`,
`media/Inventory_Analysis_Dashboard_Demo.mp4`. The supplied dashboard PDF, visuals,
PBIP project, and demo videos are recorded as project artifacts; the Power BI
`.pbix` was converted from the supplied PBIP on 2026-12-27
(`powerbi/inventory_stockout_dashboard.pbix`; see `reports/pbix_conversion_report.md`)
and still contains only the supplied blank page + 12 KPI measures. The demo
videos are slide-style walkthroughs (Google Drive links supplied and verified
2026-12-27; see `media/README.md` and `media/demo_video_link.txt`), not screen
recordings of Power BI Desktop or the converted PBIX. Evidence:
`reports/notebook_validation.md`, `reports/pbip_inspection.md`,
`reports/pbix_conversion_report.md`, `reports/pbix_verification.json`,
`powerbi/README.md`, `media/README.md`, `docs/P13_*.md`.

**Source-of-truth note:** treat `SRS_Final_v2` (+ real P7 + real data dictionary +
your P4B) as authoritative. My `docs/P3_SRS_Final_v2.md`, `docs/P7…`, `docs/data_dictionary.md`,
`reports/p4b…`, `docs/P4…` are **reconstructed**, not identical; **reconciliation +
conflicts + Kaggle status: `docs/reconciliation_srs_v2.md`.** No silent changes.

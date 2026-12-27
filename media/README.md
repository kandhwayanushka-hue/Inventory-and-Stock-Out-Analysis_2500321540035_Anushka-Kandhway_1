# media/ — user-supplied demo videos

Two MP4 demo videos were supplied by the user on 2026-12-27 (copied verbatim
from `C:\Users\ADMIN\Downloads`; originals also preserved verbatim in
`docs/originals/`). Both are **presentation/slide-style walkthrough videos**
(rendered text-and-chart slides), **not screen recordings** of the repository
UI, Power BI Desktop, or the converted PBIX. Neither has an audio track.

| File | Size (bytes) | SHA-256 | Duration | Video | Visible slides |
|---|---:|---|---|---|---|
| `Inventory_Stockout_Analysis_Repo_Demo.mp4` | 484,377 | `00e78d3b36e1c89046db2202e1e433e1cd95f4234178a2d3edca6c77f974f9a3` | 00:01:09.97 | 1280×720 · 30 fps · H.264 High / yuv420p · ~52 kb/s · no audio | 8 numbered slides (`02`–`09`), each ~7 s; black intro ~0–7 s, black tail ~63–70 s |
| `Inventory_Analysis_Dashboard_Demo.mp4` | 291,654 | `fb80cbd7f9684f47a9e1acac58b12e11eee99bc5a695e8a51af97096d3e118ac` | 00:00:42.00 | 1280×720 · 25 fps · H.264 High / yuv420p · ~52 kb/s · no audio | 6 slides (`01`–`06`), each ~6 s (last held longer) |

Inspection was done by decoding frames with ffmpeg (no audio stream reported by
ffmpeg) and reading the visible slide text.

## `Inventory_Stockout_Analysis_Repo_Demo.mp4`

Footer: `INVENTORY & STOCK-OUT ANALYSIS • PROJECT DEMO`. Visible slide topics:

- `02 / THE PROBLEM` — why stock-out analysis matters (stock-out, overstock,
  decision gap)
- `03 / DATA & PROVENANCE` — 73,100 sales records, 20 products, 20 warehouses,
  8 suppliers, 71 purchase orders; synthetic layer seed 42; Kaggle licence
  status unknown / not verified
- `04 / PYTHON PIPELINE` — generate → integrate → clean → analyse; 35 Python
  unit tests passed; notebook 9/9 code cells executed
- `05 / REPLENISHMENT LOGIC` — ADD, SS = 1.65 × daily-demand σ × √(lead time),
  ROP = ADD × lead time + safety stock; alert labels `HEALTHY`,
  `WARNING_BELOW_ROP`, `CRITICAL_ZERO_STOCK`, `NO_DEMAND`
- `06 / ANALYSIS SNAPSHOT` — 9,975,582 units sold, 862,403 current stock
  quantity, 24,236 units on order; 238 `HEALTHY`, 161 `WARNING_BELOW_ROP`,
  0 critical zero-stock rows
- `07 / DATABASE LAYER` — Oracle SQL & PL/SQL; notes execution evidence on a
  disposable Oracle 21c XE test container and re-run in own Oracle for sign-off
- `08 / POWER BI STATUS` — model verified, report build remains: 6 tables,
  12 KPI measures, 1 blank page, 0 report visuals; also supplied: 3-page
  dashboard PDF + 11 static chart/KPI PNGs (not PBIX screenshots); still
  pending: 4-page PBIX report, ROP/alert DAX, PBIX screenshots and publish link
- `09 / SUMMARY` — "Reproducible analysis. Transparent limitations." Next steps:
  complete the 4-page Power BI report and alert measures; re-run Oracle scripts
  in the target environment; confirm licence before redistributing data.
  **Observed defect:** on this slide (~56–63 s, visible at ~60 s) the final
  bullet's text overlaps another line, making it unreadable as rendered.

The video has no visible slide `01` (the first ~7 s is black) and ends with
~7 s black.

## `Inventory_Analysis_Dashboard_Demo.mp4`

Footer: `INVENTORY ANALYSIS DASHBOARD • PROJECT WALKTHROUGH`. Visible slide
topics:

- `01 / 06` — title: Inventory Analysis Dashboard ("Power BI Project Demo")
- `02 / 06` — core performance indicators: net sales value ₹495.0M, units sold
  9.98M, sales records 73,100, avg. selling price ₹55.14
- `03 / 06` — monthly net sales value line chart (2022-01 to 2024-01)
- `04 / 06` — units sold by category bar chart
- `05 / 06` — inventory position: current stock 862,403, stock on order 24,236,
  warehouses 20, purchase orders 71
- `06 / 06` — "One model. Multiple perspectives." data-model summary
  (sales transactions + date dimension, inventory snapshots + warehouse
  details, product references + purchase-order records; synthetic-flags note)

The charts/figures shown are from the supplied dashboard PDF / static visuals;
the video is **not** a screen recording of the converted PBIX (whose only page
is blank) and does not demonstrate live slicers or DAX measures.

## Hosted links (Google Drive)

Both videos are hosted on Google Drive (links supplied by the user on
2026-12-27). On 2026-12-27 both were fetched via
`https://drive.google.com/uc?export=download&id=<FILE_ID>` and their sizes and
SHA-256 hashes matched the local files above byte-for-byte:

- Dashboard walkthrough: <https://drive.google.com/file/d/1-JNbR2yrR_UFwVKGZTrXHmZdmy5MMOOx/view?usp=sharing>
- Repository / project walkthrough: <https://drive.google.com/file/d/1NVIaAeAT8Wi9-WbGs2A3mdfQHyyPyMCQ/view?usp=sharing>

`media/demo_video_link.txt` records the same links and hashes. The hosted files
are the same slide-style videos described above — not screen recordings of
Power BI Desktop or the converted PBIX.

## Originals

Verbatim originals: `docs/originals/Inventory_Stockout_Analysis_Repo_Demo.mp4`,
`docs/originals/Inventory_Analysis_Dashboard_Demo.mp4` (same SHA-256 hashes as
above; verified equal to the files in `C:\Users\ADMIN\Downloads`).

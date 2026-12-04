# P18 â€” Final Project Audit (honest)

Compare actual artifacts vs `project_context.md`, `docs/P3_SRS_Final_v2.md`, and
the single consistent checklist. **No claim COMPLETE without evidence.** Statuses:
**COMPLETE** / **INCOMPLETE** / **NOT APPLICABLE**. (P10/P15-P18 + P11/P14 are
project-proposed labels; P11 Streamlit + P14 Excel **skipped**.)

## Status summary
| Phase | Artifact | Status | Evidence / gap |
|---|---|---|---|
| P1 | problem statement | COMPLETE (reconstructed) | `docs/P1_problem_statement.md`; verify vs instructor |
| P2 | synopsis | COMPLETE (reconstructed) | `docs/P2_project_synopsis.md`; verify |
| P3 | SRS Final v2 | COMPLETE (reconstructed, internally consistent) | `docs/P3_SRS_Final_v2.md`; official instructor template reconcile; not Claude-signed-off |
| P4 | dataset selection + synthetic + provenance + seed | COMPLETE | `docs/P4_*`, `src/01*`; raw sha256; **Kaggle licence UNKNOWN** |
| P4B | combined uncleaned + 8 FK + report | COMPLETE | `data/raw/combined`, `reports/p4b_*` |
| P6 | cleaning + quarantine + data-quality + rules | COMPLETE (Python) | `data/cleaned`, `data/quarantine`, `reports/p6_*`, `docs/P6_cleaning_rules.md`, `reports/data_cleaning_log.csv` |
| P7 | DB design + Mermaid ER + norm + Oracle | COMPLETE | `docs/P7_database_design.md`, `docs/data_dictionary.md` |
| P8 | Oracle DDL/constraints/seq/load/verify | INCOMPLETE | `sql/01..05` authored; **Oracle NOT EXECUTED** (no server); verify + run |
| P9 | SQL analysis + views + PL/SQL + manual ROP10 | INCOMPLETE | `sql/06..08`, `docs/rop_manual_verification_10_skus.md`, `reports/p9_analysis_report.md`; Python mirror PASS; **Oracle NOT EXECUTED** |
| P10 | integration + validation + test cases | INCOMPLETE | `reports/p10_*`; Python PASS; **cross-layer Oracle NOT EXECUTED** |
| P11 | Streamlit | NOT APPLICABLE | skipped |
| P12 | Power BI dashboard | INCOMPLETE | `docs/P12*`, `powerbi/`, mirror CSVs; **Power BI NOT built; no PBIX** |
| P13 | dashboard PDF + deployment | INCOMPLETE | `docs/P13*`; **no PDF/link; honest** |
| P14 | Excel route | NOT APPLICABLE | skipped |
| P15 | testing + results | INCOMPLETEâ†’(see) | **Python PASS (35)** + evidence; `reports/p15_testing`; Oracle/Power BI NOT EXECUTED |
| P16 | README + data dictionary + user guide + ER | COMPLETE | `README.md`, `docs/*`, `docs/data_dictionary.md`, `docs/P7*`; user-guide section in README |
| P17 | GitHub + demo + .gitignore + no secrets + reproducible | INCOMPLETEâ†’(see) | repo connected + pushed; no secrets; raw-Kaggle gitignored (licence unknown); **demo script `docs/demo_script.md`**; verify remote |
| P18 | final audit | COMPLETE (this doc) | honest |

## Missing / incomplete (prioritized work remaining)
1. **Run Oracle P8/P9/P10** in SQL Developer; verify counts + MINUS + FK +
   numeric parity vs Python + manual ROP10; mark PASS only with evidence.
2. **Build Power BI P12 + P13** PBIX + PDF; verify DAX parity; publish only if
   account; record real link; no fabricated insights. (`docs/P12/13`.)
3. **Kaggle licence + owner verification** before any raw redistribution;
   keep raw gitignored until confirmed. Filename title unverified offline.
4. **Reconcile official instructor deliverable list + AC** with
   `docs/P3_SRS_Final_v2.md` + this checklist; **one final list; not arbitrarily
   cut**; confirm AC counts. (Single source reconstructed; verify.)
5. **Optional original Claude/Gemini P3 artifacts** (`SRS_Final_v2.docx/.pdf`)
   not on disk; reconstructed in-repo. Review + approve.
6. **Demo video + screenshots** (not produced); `docs/demo_script.md` provided.
7. **Rename / verify remote repo name + branch `main`**; confirm push success;
   no secrets; `.gitignore`. (Done by tooling; verify `git ls-remote`.)

## Naming-convention audit
`lower_snake_case` tables/columns; `combined_*_uncleaned.csv`; `cleaned_*.csv`;
`data/raw|raw/combined|synthetic|cleaned|quarantine|powerbi_exports`;
`data/raw/kaggle/retail_store_inventory.csv`; `data/raw/kaggle/archive.zip`
(renamed from `archive (6).zip`, contents untouched); `src/01_*`, `01b_*`,
`02_*`, `03_*`, `inventory_calc.py`; `sql/01..08`; `docs/P1/P2/P3_SRS_Final_v2/
P4/P6/P7/P12/P13/P15/P18`; `reports/p4b_*`, `p6_*`, `p9_*`, `p10_*`,
`p15_testing`; `SRS_Final_v2`; original `project_context.md`. **No empty
nested `src/src/...`; no 0-byte scripts; no secrets.**

## Honesty confirmations
- No invented dataset sources/licences; no invented Kaggle stats (all verified
  or marked unknown); no invented test PASS; no claimed Oracle/Power BI run;
  no claimed PBIX/PDF/link; no fabricated business insights; raw Kaggle
  byte-identical (sha256); no silent data deletion; quarantine + log; seed 42;
  no SQLite; provenance retained; original `A-` typo corrected.

# P1 — Problem Statement

*Reconstructed in this repository from `project_context.md` + the supplied
chats. Not instructor-approved; verify against your official assignment.*

## Title
Inventory and Stock-Out Analysis (B.Tech 2nd-year, Operations / IT / Supply Chain).

## Problem
Retailers frequently run out of stock or hold excess inventory because reorder
decisions are not driven by measured demand, supplier lead time, and safety
stock. A stock-out loses sales and damages customer trust; overstock ties up
capital. There is no single, trustworthy view that ties **sales**, **inventory
levels**, **suppliers/lead time**, and **replenishment (purchase orders)** together.

## Objective
Analyse inventory and sales data; identify stock-out risk; **calculate reorder
points**; **generate stock alerts**; quantify **stock cover**; and present an
interactive **Power BI dashboard**. Use a hybrid dataset (real Kaggle sales +
synthetic supply-chain attributes); keep calculations **identical across
Python, Oracle SQL/PL/SQL, and Power BI**; preserve reproducibility and data
lineage.

## Core business requirements
1. Identify zero-stock products.
2. Calculate reorder points (`ROP = ADD*LT + SS`; `SS = 1.65*sigma_D*sqrt(LT)`).
3. Identify products requiring replenishment.
4. Calculate stock cover in days.
5. Analyse sales trends (daily / monthly / product / category).
6. Examine supplier lead-time variation.
7. Handle negative stock, missing values, zero-sales (quarantine + document; never silently delete).
8. Manually verify reorder points for 10 products.
9. Consistent alerting with exact labels + precedence (`docs/project_decisions.md`).

## Scope
In scope: Python prep + synthetic data, Oracle schema/views/PL/SQL, analysis +
KPIs, Power BI dashboard, testing + documentation + GitHub. Out of scope:
SQLite, production ordering automation, ML demand forecasting beyond a provided
field, Streamlit (P11 skipped), Excel route (P14 skipped).

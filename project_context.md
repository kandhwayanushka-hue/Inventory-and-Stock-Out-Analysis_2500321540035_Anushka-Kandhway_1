
# PROJECT MASTER CONTEXT

Project: Inventory and Stock-Out Analysis

Project type: End-to-end Data Analytics project.

Academic context: B.Tech 2nd Year Data Analytics project.

Domain: Operations, IT and Supply Chain Management.

## Objective
Analyse inventory and sales data, identify stock-out risks, calculate reorder points, generate stock alerts and create an interactive Power BI dashboard.

## Mandatory technology stack
- Python
- Pandas
- NumPy
- Matplotlib / Seaborn
- Oracle SQL
- Oracle PL/SQL
- Power BI
- GitHub

## Dataset strategy
Use a hybrid dataset:
1. Public Kaggle dataset for real-world sales/product information.
2. Synthetic Python-generated data for missing supplier, inventory,
   warehouse and replenishment information.

Preserve original source files.
Clearly identify synthetic records.
Use a fixed random seed.
Maintain raw and cleaned datasets separately.
Document dataset licences and sources.

## Core business requirements
1. Identify zero-stock products.
2. Calculate reorder points.
3. Identify products requiring replenishment.
4. Calculate stock cover in days.
5. Analyse sales trends.
6. Examine supplier lead-time variation.
7. Handle negative stock, missing values and zero-sales items.
8. Manually verify reorder points for 10 products.

## Reorder point formula
ROP = (Average Daily Demand * Lead Time) + Safety Stock   [ROP = ADD * LT + SS]

Document all assumptions and units.

## Required outputs
- Problem statement
- Project synopsis
- SRS document
- Raw and cleaned datasets
- Synthetic data generator
- Data dictionary
- Python cleaning scripts and notebooks
- Data-quality report and log
- Oracle DDL, data-loading scripts and SQL queries
- Oracle views
- PL/SQL stock-alert procedure
- ER/star-schema diagram
- Python charts and KPI results
- Power BI PBIX dashboard
- Detailed dashboard PDF
- Insights summary
- Test cases and results
- README
- GitHub repository
- Deployed dashboard link
- Demo video

## Rules
- Do not invent dataset sources or licences.
- Do not silently delete data.
- Document every cleaning operation.
- Use consistent column names and data types.
- Use primary keys, foreign keys and constraints.
- Do not substitute SQLite for Oracle.
- Never fabricate test results.
- Test generated code before marking it complete.
- Keep all calculations consistent across Python, SQL and Power BI.
- Explain code in beginner-friendly language.
- Preserve reproducibility.
- Use realistic business data and clearly document assumptions.

# Power BI DAX measures (consistent with Python + Oracle)

Source `v_inventory_reorder` unless noted. **No intermediate rounding; display
rounding only (`FORMAT`, `ROUND(...,4)` in output).** Locked formulas
(`docs/project_decisions.md`). `ADD` reserved in Oracle; DAX name `avg_daily_demand`.
**NOT BUILT/EXECUTED in the PBIX** — these design measures are not in the
supplied model; the converted PBIX contains only the 12 supplied base KPI measures
(`reports/pbix_conversion_report.md`).

## KPIs
```
Total Products        = DISTINCTCOUNT( v_products[product_id] )
Total Stock Quantity  = SUM( v_inventory[current_stock] )
Total Inventory Rows  = COUNTROWS( v_inventory )
Total Sales           = SUM( v_sales[units_sold] )
Total Transactions    = COUNTROWS( v_sales )
Total Units Ordered   = SUM( v_sales[units_ordered] )
Zero Sales Transactions = CALCULATE( COUNTROWS( v_sales ), v_sales[units_sold] = 0 )
Total On Order Qty    = SUM( v_inventory[on_order_qty] )
```
## Reorder point inputs (column or measure; same as Oracle)
```
Avg Daily Demand (ADD) =
    VAR tot = CALCULATE( SUM( v_daily_demand[units_sold] ) )
    VAR obs = CALCULATE( COUNTROWS( v_daily_demand ) )
    RETURN IF( obs = 0, 0, DIVIDE( tot, obs ) )
-- simplest on v_inventory_reorder: [avg_daily_demand]

Sigma D (sample) = CALCULATE( STDEV.S( v_daily_demand[units_sold] ) )   -- STDEV.S = sample ddof=1
-- N < 2 -> BLANK + sigma_status 'INSUFFICIENT_DATA'; sigma treated as 0 -> SS=0

Safety Stock (SS) =
    VAR z = 1.65
    VAR sd = COALESCE( SELECTEDVALUE( v_inventory_reorder[sigma_d] ), 0 )
    VAR lt = COALESCE( SELECTEDVALUE( v_inventory_reorder[lead_time_days] ), 0 )
    RETURN IF( lt > 0, z * sd * SQRT( lt ), 0 )
-- or use precomputed [safety_stock] from Oracle. NO rounding here.

Reorder Point (ROP) =
    [Avg Daily Demand (ADD)] * COALESCE( SELECTEDVALUE( v_inventory_reorder[lead_time_days] ), 0 ) + [Safety Stock (SS)]
-- or use precomputed [reorder_point]. ROP = ADD*LT + SS.

Stock Cover Days =
    VAR a = [Avg Daily Demand (ADD)]
    RETURN IF( a = 0, BLANK(), DIVIDE( SUM( v_inventory[current_stock] ), a ) )   -- ADD=0 -> NO_DEMAND, blank not infinite
```
## Alert precedence (EXACT labels; one measure OR use Oracle [alert_type])
```
Alert Type =
    VAR a = [Avg Daily Demand (ADD)]
    VAR s = SUM( v_inventory[current_stock] )
    VAR r = [Reorder Point (ROP)]
    RETURN
        SWITCH( TRUE(),
            a = 0, "NO_DEMAND",
            s = 0, "CRITICAL_ZERO_STOCK",
            r <> BLANK() && s <= r, "WARNING_BELOW_ROP",
            "HEALTHY" )
```
Prefer `v_inventory_reorder[alert_type]` / `v_stock_alerts[alert_type]` so all
layers agree. Conditional formatting on the 4 labels.
## Replenishment
```
Products Requiring Replenishment = CALCULATE( COUNTROWS( v_inventory_reorder ), v_inventory_reorder[needs_replenishment] = 1 )
Critical Zero Stock = CALCULATE( COUNTROWS( v_inventory_reorder ), v_inventory_reorder[alert_type] = "CRITICAL_ZERO_STOCK" )
Warning Below ROP   = CALCULATE( COUNTROWS( v_inventory_reorder ), v_inventory_reorder[alert_type] = "WARNING_BELOW_ROP" )
No Demand           = CALCULATE( COUNTROWS( v_inventory_reorder ), v_inventory_reorder[alert_type] = "NO_DEMAND" )
Healthy             = CALCULATE( COUNTROWS( v_inventory_reorder ), v_inventory_reorder[alert_type] = "HEALTHY" )
Inventory Health %  = DIVIDE( [Healthy], COUNTROWS( v_inventory_reorder ) )
Replenishment Gap   = [Reorder Point (ROP)] - SUM( v_inventory[current_stock] )
Suggested Order Qty = MAX( 0, CEILING( [Reorder Point (ROP)] - SUM( v_inventory[current_stock] ), 1 ) )
```
## Sales
```
Monthly Sales = SUM( v_sales[units_sold] )  -- with v_dim_date on month
Product Sales = CALCULATE( SUM( v_sales[units_sold] ), ALLEXCEPT( v_sales, v_sales[product_id] ) )
Category Sales = CALCULATE( SUM( v_sales[units_sold] ), ALLEXCEPT( v_sales, v_sales[category] ) )
```
## Supplier
```
Avg Lead Time = AVERAGE( v_suppliers[lead_time_days] )
Min/Max Lead Time = MIN/MAX( v_suppliers[lead_time_days] )
Sample Lead-Time Sigma = STDEV.S( v_suppliers[lead_time_days] )
PO Ordered = SUM( v_purchase_orders[ordered_qty] )
PO Received = SUM( v_purchase_orders[received_qty] )
```
Display rounding example: `FORMAT( [Reorder Point (ROP)], "#,0.0000" )`. Keep stored values unrounded.

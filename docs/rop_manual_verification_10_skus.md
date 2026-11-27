# ROP Manual Verification â€” 10 product x warehouse rows

Manual arithmetic cross-check of **ROP = ADD x LT + SS**, **SS = 1.65 x sigma_D x sqrt(LT)** (sample sigma, ddof=1, zero-sales days included). `computed` = library output; `manual` = recomputed independently in this script from raw daily values; `match` = equal within 1e-6. Numbers below are actual outputs of this run. Rounding is display-only (4 dp).

| # | product_id | warehouse_id | total_units_sold | observed_days | ADD | sigma_D | LT (days) | SS | ROP computed | ROP manual | match |
|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---|
| 1 | P0001 | WH002 | 22924.0 | 171 | 134.0585 | 100.6344 | 4.0 | 332.0935 | 868.3274 | 868.3274 | YES |
| 2 | P0001 | WH003 | 26561.0 | 194 | 136.9124 | 111.5427 | 4.0 | 368.091 | 915.7405 | 915.7405 | YES |
| 3 | P0001 | WH004 | 23628.0 | 178 | 132.7416 | 104.4073 | 4.0 | 344.5441 | 875.5103 | 875.5103 | YES |
| 4 | P0001 | WH005 | 29098.0 | 200 | 145.49 | 118.6802 | 4.0 | 391.6447 | 973.6047 | 973.6047 | YES |
| 5 | P0001 | WH006 | 22421.0 | 173 | 129.6012 | 107.5235 | 4.0 | 354.8275 | 873.2321 | 873.2321 | YES |
| 6 | P0001 | WH007 | 24437.0 | 170 | 143.7471 | 112.7906 | 4.0 | 372.2091 | 947.1973 | 947.1973 | YES |
| 7 | P0001 | WH008 | 30043.0 | 188 | 159.8032 | 113.1085 | 4.0 | 373.258 | 1012.4707 | 1012.4707 | YES |
| 8 | P0001 | WH009 | 23201.0 | 179 | 129.6145 | 106.8129 | 4.0 | 352.4827 | 870.9408 | 870.9408 | YES |
| 9 | P0001 | WH010 | 22369.0 | 182 | 122.9066 | 104.8868 | 4.0 | 346.1263 | 837.7527 | 837.7527 | YES |
| 10 | P0001 | WH011 | 27319.0 | 196 | 139.3827 | 109.3894 | 4.0 | 360.9849 | 918.5155 | 918.5155 | YES |

**All 10 match: True**

Verification method: recompute ADD, sample sigma_D, SS and ROP from raw daily `units_sold` independently of `inventory_calc`, compare to library output. 
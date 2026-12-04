LOAD DATA
INFILE 'data/cleaned/cleaned_sales.csv'
SKIP 1
APPEND INTO TABLE sales
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( sale_id, sale_date DATE "YYYY-MM-DD", store_id, product_id, category, region,
  warehouse_id, inventory_level, units_sold, units_ordered, demand_forecast,
  price, discount, weather_condition, holiday_promotion, competitor_pricing,
  seasonality, data_source, is_synthetic, warehouse_is_synthetic )

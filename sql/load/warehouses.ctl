LOAD DATA
INFILE 'data/cleaned/cleaned_warehouses.csv'
SKIP 1
APPEND INTO TABLE warehouses
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( warehouse_id, store_id, region, warehouse_name, city, capacity_units, data_source, is_synthetic )

LOAD DATA
INFILE 'data/cleaned/cleaned_products.csv'
SKIP 1
APPEND INTO TABLE products
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( product_id, data_source, is_synthetic )

LOAD DATA
INFILE 'data/cleaned/cleaned_products.csv'
APPEND INTO TABLE products
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( product_id, data_source, is_synthetic )

LOAD DATA
INFILE 'data/cleaned/cleaned_suppliers.csv'
SKIP 1
APPEND INTO TABLE suppliers
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( supplier_id, supplier_name, lead_time_days, contact_email, payment_terms_days,
  supplier_rating, data_source, is_synthetic, lead_time_days_flag )

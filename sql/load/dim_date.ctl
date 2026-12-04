LOAD DATA
INFILE 'data/cleaned/dim_date.csv'
SKIP 1
APPEND INTO TABLE dim_date
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
( date_id, full_date DATE "YYYY-MM-DD", day, day_name, day_of_week, is_weekend,
  week_of_year, month, month_name, month_start_date DATE "YYYY-MM-DD", quarter, year )

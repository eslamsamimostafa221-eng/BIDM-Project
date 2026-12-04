import sqlite3

ddl = """
CREATE TABLE IF NOT EXISTS Dim_Household (
  household_key INTEGER PRIMARY KEY,
  age_desc TEXT, marital_status_code TEXT, income_desc TEXT,
  homeowner_desc TEXT, hh_comp_desc TEXT,
  household_size_desc TEXT, kid_category_desc TEXT);

CREATE TABLE IF NOT EXISTS Dim_Product (
  product_id INTEGER PRIMARY KEY,
  manufacturer INTEGER, department TEXT, brand TEXT,
  commodity_desc TEXT, sub_commodity_desc TEXT, curr_size_of_product TEXT);

CREATE TABLE IF NOT EXISTS Dim_Date (
  date_key INTEGER PRIMARY KEY,
  week_no INTEGER, month INTEGER, quarter INTEGER, year INTEGER);

CREATE TABLE IF NOT EXISTS Dim_Time (
  time_key INTEGER PRIMARY KEY,
  hour INTEGER, day_part TEXT);

CREATE TABLE IF NOT EXISTS Dim_Store (
  store_id INTEGER PRIMARY KEY,
  store_name TEXT DEFAULT 'Unknown Store'
);

CREATE TABLE IF NOT EXISTS Dim_Campaign (
  campaign_id INTEGER PRIMARY KEY,
  description TEXT, start_day INTEGER, end_day INTEGER);

CREATE TABLE IF NOT EXISTS Fact_Sales (
  sales_key INTEGER PRIMARY KEY,
  basket_id INTEGER,
  household_key INTEGER REFERENCES Dim_Household,
  product_id INTEGER REFERENCES Dim_Product,
  store_id INTEGER REFERENCES Dim_Store,
  date_key INTEGER REFERENCES Dim_Date,
  time_key INTEGER REFERENCES Dim_Time,
  quantity INTEGER, sales_value REAL, retail_disc REAL,
  coupon_disc REAL, coupon_match_disc REAL, net_sales REAL);

CREATE TABLE IF NOT EXISTS Fact_Coupon_Redemption (
  redemption_id INTEGER PRIMARY KEY,
  household_key INTEGER REFERENCES Dim_Household,
  date_key INTEGER REFERENCES Dim_Date,
  coupon_upc INTEGER,
  campaign_id INTEGER REFERENCES Dim_Campaign,
  redeemed INTEGER DEFAULT 1);
"""

con = sqlite3.connect("../dunnhumby_dw.db")
con.executescript(ddl)
print(con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
con.close()
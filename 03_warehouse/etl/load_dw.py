import sqlite3
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[2]
raw, clean = root / "02_data" / "raw", root / "02_data" / "cleaned"
db = root / "03_warehouse" / "dunnhumby_dw.db"
db.unlink(missing_ok=True)  # rebuild from scratch on every run

ddl = """
CREATE TABLE Dim_Household (household_key INTEGER PRIMARY KEY,
  age_desc TEXT, marital_status_code TEXT, income_desc TEXT, homeowner_desc TEXT,
  hh_comp_desc TEXT, household_size_desc TEXT, kid_category_desc TEXT);
CREATE TABLE Dim_Product (product_id INTEGER PRIMARY KEY, manufacturer INTEGER,
  department TEXT, brand TEXT, commodity_desc TEXT, sub_commodity_desc TEXT,
  curr_size_of_product TEXT, is_bulk_unit INTEGER);
CREATE TABLE Dim_Date (date_key INTEGER PRIMARY KEY, week_no INTEGER, month INTEGER,
  quarter INTEGER, year INTEGER, date TEXT, month_name TEXT, day_name TEXT);
CREATE TABLE Dim_Time (time_key INTEGER PRIMARY KEY, hour INTEGER, day_part TEXT);
CREATE TABLE Dim_Store (store_id INTEGER PRIMARY KEY, store_name TEXT);
CREATE TABLE Dim_Campaign (campaign_id INTEGER PRIMARY KEY, description TEXT,
  start_day INTEGER, end_day INTEGER);
CREATE TABLE Fact_Sales (sales_key INTEGER PRIMARY KEY,
  household_key INTEGER REFERENCES Dim_Household,
  product_id INTEGER REFERENCES Dim_Product,
  store_id INTEGER REFERENCES Dim_Store,
  date_key INTEGER REFERENCES Dim_Date,
  time_key INTEGER REFERENCES Dim_Time,
  basket_id INTEGER, quantity INTEGER, sales_value REAL, retail_disc REAL,
  coupon_disc REAL, coupon_match_disc REAL);
CREATE TABLE Fact_Coupon_Redemption (redemption_id INTEGER PRIMARY KEY,
  household_key INTEGER REFERENCES Dim_Household,
  date_key INTEGER REFERENCES Dim_Date,
  campaign_id INTEGER REFERENCES Dim_Campaign,
  coupon_upc INTEGER, redeemed INTEGER);
"""
con = sqlite3.connect(db)
con.executescript(ddl)

def load(df, table):
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({table})")]
    df[cols].to_sql(table, con, if_exists="append", index=False, chunksize=50000)
    print(table, len(df))

def read(name):
    return pd.read_csv(raw / f"{name}.csv").rename(columns=str.lower)

load(pd.read_csv(clean / "dim_household.csv"), "Dim_Household")
load(pd.read_csv(clean / "dim_product.csv"), "Dim_Product")
date = pd.read_csv(clean / "dim_time.csv").rename(columns={
    "day_key": "date_key", "month_no": "month", "quarter_no": "quarter", "year_no": "year"})
load(date, "Dim_Date")

def day_part(h):
    if 5 <= h < 12: return "Morning"
    if 12 <= h < 17: return "Afternoon"
    if 17 <= h < 21: return "Evening"
    return "Night"

time = pd.DataFrame({"time_key": range(24)})
time["hour"] = time["time_key"]
time["day_part"] = time["hour"].map(day_part)
load(time, "Dim_Time")

store = pd.read_csv(clean / "dim_store.csv")
store["store_name"] = "Unknown Store"
load(store, "Dim_Store")
load(read("campaign_desc").rename(columns={"campaign": "campaign_id"}), "Dim_Campaign")

# Fact_Sales: same cleaning rules as build_tables.py
fact = read("transaction_data").rename(columns={"day": "date_key"})
fact = fact[(fact["quantity"] > 0) & (fact["sales_value"] > 0)].copy()
for c in ["retail_disc", "coupon_disc", "coupon_match_disc"]:
    fact[c] = (-fact[c]).clip(lower=0)
fact["time_key"] = fact["trans_time"] // 100  # HHMM -> hour
fact["sales_key"] = range(1, len(fact) + 1)
load(fact, "Fact_Sales")

red = read("coupon_redempt").rename(columns={"day": "date_key", "campaign": "campaign_id"})
red["redemption_id"] = range(1, len(red) + 1)
red["redeemed"] = 1
load(red, "Fact_Coupon_Redemption")

con.commit()
print("Foreign key errors:", len(con.execute("PRAGMA foreign_key_check").fetchall()))
con.close()

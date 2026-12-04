import sqlite3
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
con = sqlite3.connect(root / "03_warehouse" / "dunnhumby_dw.db")

s = con.execute("""
SELECT SUM(sales_value), COUNT(DISTINCT basket_id), COUNT(DISTINCT household_key),
       SUM(retail_disc + coupon_disc + coupon_match_disc)
FROM Fact_Sales""").fetchone()
sales, baskets, households, discounts = s

redeemers = {r[0] for r in con.execute(
    "SELECT DISTINCT household_key FROM Fact_Coupon_Redemption")}
targeted = set(pd.read_csv(root / "02_data" / "raw" / "campaign_table.csv")["household_key"])
con.close()

kpis = pd.DataFrame([
    ("Total Sales", round(sales, 2)),
    ("Average Basket Value", round(sales / baskets, 2)),
    ("Purchase Frequency (baskets per household)", round(baskets / households, 2)),
    ("Coupon Redemption Rate %", round(100 * len(redeemers & targeted) / len(targeted), 2)),
    ("Discount Rate %", round(100 * discounts / sales, 2)),
], columns=["KPI", "Value"])

print(kpis.to_string(index=False))
kpis.to_csv(root / "05_analysis" / "kpis.csv", index=False)
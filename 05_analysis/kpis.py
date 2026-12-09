import sqlite3
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
con = sqlite3.connect(root / "03_warehouse" / "dunnhumby_dw.db")

# All KPIs are calculated on the analysis window only (2024-05-01 to 2025-11-30).
# v_sales_window = Fact_Sales rows whose date has in_analysis_window = 1
s = con.execute("""
SELECT SUM(sales_value), COUNT(DISTINCT basket_id), COUNT(DISTINCT household_key),
       SUM(retail_disc + coupon_disc + coupon_match_disc)
FROM v_sales_window""").fetchone()
sales, baskets, households, discounts = s

# coupon redemptions that happened inside the same window
redemptions = con.execute("""
SELECT r.household_key
FROM Fact_Coupon_Redemption r
JOIN Dim_Date d ON r.date_key = d.date_key
WHERE d.in_analysis_window = 1""").fetchall()
redeemers = {r[0] for r in redemptions}
targeted = set(pd.read_csv(root / "02_data" / "raw" / "campaign_table.csv")["household_key"])
con.close()

kpis = pd.DataFrame([
    ("Total Sales", round(sales, 2)),
    ("Average Basket Value", round(sales / baskets, 2)),
    ("Purchase Frequency (baskets per household)", round(baskets / households, 2)),
    ("Coupon Redemption Rate %", round(100 * len(redeemers & targeted) / len(targeted), 2)),
    ("Discount Rate %", round(100 * discounts / sales, 2)),
    ("Total Discount", round(discounts, 2)),
    ("Baskets", baskets),
    ("Active Households", households),
    ("Coupons Redeemed", len(redemptions)),
], columns=["KPI", "Value"])

print("KPIs on analysis window (May 2024 - Nov 2025)")
print(kpis.to_string(index=False))
kpis.to_csv(root / "05_analysis" / "kpis.csv", index=False)

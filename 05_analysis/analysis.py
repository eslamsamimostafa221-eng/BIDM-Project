import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

con = sqlite3.connect("03_warehouse/dunnhumby_dw.db")

# ---------- 1. Monthly sales and active households (is the growth real?) ----------
# Note: this section uses ALL data on purpose, to show the warm-up effect (Jan-Apr 2024)
# and the incomplete Dec 2025. Sections 2-5 use v_sales_window (May 2024 - Nov 2025),
# like the KPIs and the dashboards.
monthly = pd.read_sql_query("""
SELECT d.year, d.month,
       SUM(f.sales_value) AS sales,
       COUNT(DISTINCT f.household_key) AS active_households,
       COUNT(DISTINCT f.basket_id) AS baskets
FROM Fact_Sales f
JOIN Dim_Date d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month
""", con)
monthly["sales_per_household"] = monthly["sales"] / monthly["active_households"]
monthly["period"] = monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2)
print(monthly)
monthly.to_csv("05_analysis/monthly_summary.csv", index=False)

plt.figure(figsize=(10, 4))
plt.plot(monthly["period"], monthly["sales"], marker="o")
plt.xticks(rotation=90)
plt.title("Monthly sales")
plt.tight_layout()
plt.savefig("05_analysis/monthly_sales.png")
plt.close()

plt.figure(figsize=(10, 4))
plt.plot(monthly["period"], monthly["active_households"], marker="o", color="green")
plt.xticks(rotation=90)
plt.title("Active households per month")
plt.tight_layout()
plt.savefig("05_analysis/active_households.png")
plt.close()

# ---------- 2. Top departments ----------
dept = pd.read_sql_query("""
SELECT p.department, SUM(f.sales_value) AS sales
FROM v_sales_window f
JOIN Dim_Product p ON f.product_id = p.product_id
GROUP BY p.department
ORDER BY sales DESC
LIMIT 10
""", con)
dept["share_percent"] = (100 * dept["sales"] / dept["sales"].sum()).round(1)
print(dept)
dept.to_csv("05_analysis/top_departments.csv", index=False)

plt.figure(figsize=(8, 4))
plt.barh(dept["department"], dept["sales"])
plt.gca().invert_yaxis()
plt.title("Top 10 departments by sales")
plt.tight_layout()
plt.savefig("05_analysis/top_departments.png")
plt.close()

# ---------- 3. Basket value distribution ----------
baskets = pd.read_sql_query("""
SELECT basket_id, SUM(sales_value) AS basket_value
FROM v_sales_window
GROUP BY basket_id
""", con)
print(baskets["basket_value"].describe())

plt.figure(figsize=(8, 4))
plt.hist(baskets["basket_value"], bins=50, range=(0, 150))
plt.title("Basket value distribution (0 to 150)")
plt.xlabel("Basket value")
plt.tight_layout()
plt.savefig("05_analysis/basket_distribution.png")
plt.close()

# ---------- 4. Sales by part of the day ----------
parts = pd.read_sql_query("""
SELECT t.day_part, SUM(f.sales_value) AS sales
FROM v_sales_window f
JOIN Dim_Time t ON f.time_key = t.time_key
GROUP BY t.day_part
""", con)
print(parts)
parts.to_csv("05_analysis/sales_by_day_part.csv", index=False)

# ---------- 5. Spending by income (only households with demographics) ----------
income = pd.read_sql_query("""
SELECT h.income_desc,
       COUNT(DISTINCT h.household_key) AS households,
       SUM(f.sales_value) AS sales
FROM v_sales_window f
JOIN Dim_Household h ON f.household_key = h.household_key
WHERE h.income_desc <> 'Unknown'
GROUP BY h.income_desc
""", con)
income["sales_per_household"] = (income["sales"] / income["households"]).round(2)
print(income)
income.to_csv("05_analysis/spending_by_income.csv", index=False)

# ---------- 6. Household features (RFM) for the mining phase ----------
# Uses all data (full period), so the clusters stay the same.
features = pd.read_sql_query("""
SELECT household_key,
       MAX(date_key) AS last_day,
       COUNT(DISTINCT basket_id) AS frequency,
       SUM(sales_value) AS monetary,
       SUM(retail_disc + coupon_disc + coupon_match_disc) AS total_discount
FROM Fact_Sales
GROUP BY household_key
""", con)
last_day_in_data = features["last_day"].max()
features["recency"] = last_day_in_data - features["last_day"]
features["avg_basket"] = features["monetary"] / features["frequency"]
features["discount_share"] = features["total_discount"] / features["monetary"]

coupons = pd.read_sql_query("""
SELECT household_key, COUNT(*) AS coupons_used
FROM Fact_Coupon_Redemption
GROUP BY household_key
""", con)
features = features.merge(coupons, on="household_key", how="left")
features["coupons_used"] = features["coupons_used"].fillna(0)

print(features.describe())
features.to_csv("02_data/cleaned/household_features.csv", index=False)

con.close()
print("Done")
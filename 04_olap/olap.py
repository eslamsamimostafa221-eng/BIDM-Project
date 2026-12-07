import sqlite3
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = root / "04_olap" / "results"
out.mkdir(parents=True, exist_ok=True)
con = sqlite3.connect(root / "03_warehouse" / "dunnhumby_dw.db")

queries = {
# Slice: fix one dimension (year = 2025)
"1_slice": """
SELECT d.month, d.month_name, ROUND(SUM(f.sales_value), 2) AS sales
FROM Fact_Sales f JOIN Dim_Date d ON d.date_key = f.date_key
WHERE d.year = 2025
GROUP BY d.month, d.month_name ORDER BY d.month""",

# Dice: filter on several dimensions
"2_dice": """
SELECT p.department, d.quarter, ROUND(SUM(f.sales_value), 2) AS sales
FROM Fact_Sales f
JOIN Dim_Date d ON d.date_key = f.date_key
JOIN Dim_Product p ON p.product_id = f.product_id
JOIN Dim_Time t ON t.time_key = f.time_key
WHERE d.year = 2025 AND p.department IN ('GROCERY', 'PRODUCE') AND t.day_part = 'Evening'
GROUP BY p.department, d.quarter ORDER BY p.department, d.quarter""",

# Roll-up: month -> quarter -> year
"3_rollup": """
WITH m AS (
  SELECT d.year, d.quarter, d.month, SUM(f.sales_value) AS sales
  FROM Fact_Sales f JOIN Dim_Date d ON d.date_key = f.date_key
  GROUP BY d.year, d.quarter, d.month)
SELECT 'Month' AS level, year, quarter, month, ROUND(sales, 2) AS sales FROM m
UNION ALL
SELECT 'Quarter', year, quarter, NULL, ROUND(SUM(sales), 2) FROM m GROUP BY year, quarter
UNION ALL
SELECT 'Year', year, NULL, NULL, ROUND(SUM(sales), 2) FROM m GROUP BY year
ORDER BY year, quarter, month""",

# Drill-down level 1: department
"4a_drill_department": """
SELECT p.department, ROUND(SUM(f.sales_value), 2) AS sales
FROM Fact_Sales f JOIN Dim_Product p ON p.product_id = f.product_id
GROUP BY p.department ORDER BY sales DESC""",

# Drill-down level 2: commodities inside GROCERY
"4b_drill_commodity": """
SELECT p.commodity_desc, ROUND(SUM(f.sales_value), 2) AS sales
FROM Fact_Sales f JOIN Dim_Product p ON p.product_id = f.product_id
WHERE p.department = 'GROCERY'
GROUP BY p.commodity_desc ORDER BY sales DESC""",

# Pivot: departments as rows, years as columns
"5_pivot": """
SELECT p.department,
  ROUND(SUM(CASE WHEN d.year = 2024 THEN f.sales_value ELSE 0 END), 2) AS sales_2024,
  ROUND(SUM(CASE WHEN d.year = 2025 THEN f.sales_value ELSE 0 END), 2) AS sales_2025
FROM Fact_Sales f
JOIN Dim_Date d ON d.date_key = f.date_key
JOIN Dim_Product p ON p.product_id = f.product_id
GROUP BY p.department ORDER BY sales_2025 DESC""",
}

for name, sql in queries.items():
    result = pd.read_sql_query(sql, con)
    result.to_csv(out / f"{name}.csv", index=False)
    print(f"\n=== {name} ({len(result)} rows) ===")
    print(result.head(10).to_string(index=False))
con.close()
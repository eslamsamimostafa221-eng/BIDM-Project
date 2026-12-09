import sqlite3

con = sqlite3.connect("03_warehouse/dunnhumby_dw.db")

def add_column(table, column):
    # skip if the column already exists, so the script can run many times
    names = [row[1] for row in con.execute("PRAGMA table_info(" + table + ")")]
    if column not in names:
        con.execute("ALTER TABLE " + table + " ADD COLUMN " + column + " INTEGER DEFAULT 0")

add_column("Dim_Date", "in_analysis_window")
add_column("Dim_Household", "has_demographics")

# warm-up months at the start (2024-01 to 2024-04) and the incomplete month (2025-12) are excluded
con.execute("""
UPDATE Dim_Date
SET in_analysis_window = CASE
    WHEN date >= '2024-05-01' AND date <= '2025-11-30' THEN 1 ELSE 0 END
""")

con.execute("""
UPDATE Dim_Household
SET has_demographics = CASE WHEN income_desc <> 'Unknown' THEN 1 ELSE 0 END
""")

con.execute("""
CREATE VIEW IF NOT EXISTS v_sales_window AS
SELECT f.*
FROM Fact_Sales f
JOIN Dim_Date d ON f.date_key = d.date_key
WHERE d.in_analysis_window = 1
""")

con.commit()

print("Days in window:", con.execute("SELECT SUM(in_analysis_window) FROM Dim_Date").fetchone()[0])
print("Households with demographics:", con.execute("SELECT SUM(has_demographics) FROM Dim_Household").fetchone()[0])
print("Sales rows in window:", con.execute("SELECT COUNT(*) FROM v_sales_window").fetchone()[0])
con.close()

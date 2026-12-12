import sqlite3

con = sqlite3.connect("03_warehouse/dunnhumby_dw.db")
tables = con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
for (t,) in tables:
    n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(t, n)
con.close()
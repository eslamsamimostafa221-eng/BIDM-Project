import sqlite3

con = sqlite3.connect("03_warehouse/dunnhumby_dw.db")
tables = con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
for (t,) in tables:
    cols = [row[1] for row in con.execute(f"PRAGMA table_info({t})")]
    print(t, ":", ", ".join(cols))
con.close()
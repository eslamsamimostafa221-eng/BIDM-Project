import sqlite3
import pandas as pd

con = sqlite3.connect("03_warehouse/dunnhumby_dw.db")

# ---------- 1. Fact_Campaign_Targeting: which household was targeted by which campaign ----------
targeting = pd.read_csv("02_data/raw/campaign_table.csv")
targeting = targeting.rename(columns={"CAMPAIGN": "campaign_id"})
targeting = targeting[["household_key", "campaign_id"]].drop_duplicates()

con.execute("DROP TABLE IF EXISTS Fact_Campaign_Targeting")
con.execute("""
CREATE TABLE Fact_Campaign_Targeting (
    household_key INTEGER REFERENCES Dim_Household,
    campaign_id INTEGER REFERENCES Dim_Campaign)""")
targeting.to_sql("Fact_Campaign_Targeting", con, if_exists="append", index=False)
print("Fact_Campaign_Targeting:", len(targeting))

# ---------- 2. Customer segment (from the clustering results) ----------
clusters = pd.read_csv("06_mining/technique_1/household_clusters.csv")

# name each cluster from its average spending, so the names stay correct if cluster numbers change
spend = clusters.groupby("cluster")["monetary"].mean().sort_values()
names = {}
for position, cluster_id in enumerate(spend.index):
    if position == 0:
        names[cluster_id] = "Drifting"
    elif position == len(spend) - 1:
        names[cluster_id] = "Loyal high spenders"
    else:
        names[cluster_id] = "Regular " + str(position)
if len(spend) == 3:
    names[spend.index[1]] = "Regular"
clusters["segment"] = clusters["cluster"].map(names)
print(clusters["segment"].value_counts())

columns = [row[1] for row in con.execute("PRAGMA table_info(Dim_Household)")]
if "segment" not in columns:
    con.execute("ALTER TABLE Dim_Household ADD COLUMN segment TEXT DEFAULT 'No purchases in window'")
con.execute("UPDATE Dim_Household SET segment = 'No purchases in window'")
for segment, group in clusters.groupby("segment"):
    keys = [(int(k),) for k in group["household_key"]]
    con.executemany("UPDATE Dim_Household SET segment = '" + segment + "' WHERE household_key = ?", keys)

con.commit()
print(con.execute("SELECT segment, COUNT(*) FROM Dim_Household GROUP BY segment").fetchall())
con.close()

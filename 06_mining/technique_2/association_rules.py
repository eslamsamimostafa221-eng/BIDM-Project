import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.sparse import csr_matrix

# settings you can change
TOP_ITEMS = 150        # only the most frequent commodities
MIN_SUPPORT = 0.01     # pair must appear in at least 1% of baskets
MIN_CONFIDENCE = 0.30
MIN_LIFT = 1.2

con = sqlite3.connect("03_warehouse/dunnhumby_dw.db")

# ---------- 1. Get (basket, commodity) pairs from the analysis window ----------
data = pd.read_sql_query("""
SELECT DISTINCT f.basket_id, p.commodity_desc
FROM v_sales_window f
JOIN Dim_Product p ON f.product_id = p.product_id
WHERE p.is_bulk_unit = 0
  AND p.commodity_desc <> 'NO COMMODITY DESCRIPTION'
  AND p.commodity_desc <> 'Unknown'
""", con)
con.close()
print("Rows:", len(data))

# keep only baskets with at least 2 different commodities
sizes = data.groupby("basket_id")["commodity_desc"].transform("nunique")
data = data[sizes >= 2]

# keep only the most frequent commodities
top = data["commodity_desc"].value_counts().head(TOP_ITEMS).index
data = data[data["commodity_desc"].isin(top)]
sizes = data.groupby("basket_id")["commodity_desc"].transform("nunique")
data = data[sizes >= 2]

n_baskets = data["basket_id"].nunique()
print("Baskets:", n_baskets, "| Commodities:", data["commodity_desc"].nunique())

# ---------- 2. Basket x commodity matrix (1 if the commodity is in the basket) ----------
basket_codes = data["basket_id"].astype("category").cat.codes
item_cat = data["commodity_desc"].astype("category")
item_codes = item_cat.cat.codes
items = np.array(item_cat.cat.categories)

matrix = csr_matrix((np.ones(len(data)), (basket_codes, item_codes)))
item_count = np.asarray(matrix.sum(axis=0)).ravel()   # baskets containing each item
together = (matrix.T @ matrix).tocoo()                # baskets containing both items

# ---------- 3. Support, confidence, lift for every pair ----------
rows = []
for a, b, both in zip(together.row, together.col, together.data):
    if a == b:
        continue
    support = both / n_baskets
    confidence = both / item_count[a]
    lift = both * n_baskets / (item_count[a] * item_count[b])
    rows.append((items[a], items[b], support, confidence, lift))

rules = pd.DataFrame(rows, columns=["if_buy", "then_buy", "support", "confidence", "lift"])
rules = rules[(rules["support"] >= MIN_SUPPORT) &
              (rules["confidence"] >= MIN_CONFIDENCE) &
              (rules["lift"] >= MIN_LIFT)]
rules = rules.sort_values("lift", ascending=False).round(4)

print("Rules found:", len(rules))
print(rules.head(15).to_string(index=False))
rules.to_csv("06_mining/technique_2/rules.csv", index=False)

# ---------- 4. Plot the top rules ----------
top_rules = rules.head(10)
labels = top_rules["if_buy"] + " -> " + top_rules["then_buy"]
plt.figure(figsize=(9, 5))
plt.barh(labels, top_rules["lift"])
plt.gca().invert_yaxis()
plt.title("Top 10 rules by lift")
plt.xlabel("Lift")
plt.tight_layout()
plt.savefig("06_mining/technique_2/top_rules.png")
plt.close()
print("Done")

import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, davies_bouldin_score

con = sqlite3.connect("03_warehouse/dunnhumby_dw.db")

# ---------- 1. Build household features (analysis window only) ----------
features = pd.read_sql_query("""
SELECT household_key,
       MAX(date_key) AS last_day,
       COUNT(DISTINCT basket_id) AS frequency,
       SUM(sales_value) AS monetary,
       SUM(retail_disc + coupon_disc + coupon_match_disc) AS total_discount
FROM v_sales_window
GROUP BY household_key
""", con)

window_end = pd.read_sql_query(
    "SELECT MAX(date_key) AS d FROM Dim_Date WHERE in_analysis_window = 1", con)["d"][0]

features["recency"] = window_end - features["last_day"]
features["avg_basket"] = features["monetary"] / features["frequency"]
features["discount_share"] = features["total_discount"] / features["monetary"]

coupons = pd.read_sql_query("""
SELECT r.household_key, COUNT(*) AS coupons_used
FROM Fact_Coupon_Redemption r
JOIN Dim_Date d ON r.date_key = d.date_key
WHERE d.in_analysis_window = 1
GROUP BY r.household_key
""", con)
features = features.merge(coupons, on="household_key", how="left")
features["coupons_used"] = features["coupons_used"].fillna(0)
con.close()

cols = ["recency", "frequency", "monetary", "avg_basket", "discount_share", "coupons_used"]
print("Households:", len(features))

# ---------- 2. Prepare the data ----------
# these columns are very skewed, so we use log first
data = features[cols].copy()
for c in ["frequency", "monetary", "avg_basket", "coupons_used"]:
    data[c] = np.log1p(data[c])
data["discount_share"] = data["discount_share"].clip(0, 1)

scaled = StandardScaler().fit_transform(data)

# ---------- 3. Choose k ----------
results = []
for k in range(2, 9):
    model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(scaled)
    sil = silhouette_score(scaled, model.labels_)
    results.append((k, model.inertia_, sil))
    print("k =", k, "| inertia =", round(model.inertia_, 1), "| silhouette =", round(sil, 3))
scores = pd.DataFrame(results, columns=["k", "inertia", "silhouette"])
scores.to_csv("06_mining/technique_1/k_scores.csv", index=False)

# we look at k from 3 to 6 only (2 groups is too simple to be useful)
candidates = scores[(scores["k"] >= 3) & (scores["k"] <= 6)]
best_k = int(candidates.sort_values("silhouette", ascending=False).iloc[0]["k"])
print("Chosen k:", best_k)

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].plot(scores["k"], scores["inertia"], marker="o")
ax[0].set_title("Elbow (inertia)")
ax[1].plot(scores["k"], scores["silhouette"], marker="o", color="green")
ax[1].set_title("Silhouette score")
plt.tight_layout()
plt.savefig("06_mining/technique_1/choose_k.png")
plt.close()

# ---------- 4. Final model ----------
model = KMeans(n_clusters=best_k, n_init=10, random_state=42).fit(scaled)
features["cluster"] = model.labels_

print("Silhouette:", round(silhouette_score(scaled, model.labels_), 3))
print("Davies-Bouldin (lower is better):", round(davies_bouldin_score(scaled, model.labels_), 3))

# ---------- 5. Profile each cluster ----------
profile = features.groupby("cluster")[cols].mean().round(2)
profile["households"] = features.groupby("cluster").size()
profile["share_percent"] = (100 * profile["households"] / len(features)).round(1)
profile["total_sales"] = features.groupby("cluster")["monetary"].sum().round(0)
print(profile)
profile.to_csv("06_mining/technique_1/cluster_profile.csv")
features[["household_key", "cluster"] + cols].to_csv("06_mining/technique_1/household_clusters.csv", index=False)

# ---------- 6. Plot clusters in 2D ----------
points = PCA(n_components=2, random_state=42).fit_transform(scaled)
plt.figure(figsize=(7, 5))
for c in range(best_k):
    mask = features["cluster"] == c
    plt.scatter(points[mask, 0], points[mask, 1], s=8, label="Cluster " + str(c))
plt.legend()
plt.title("Household clusters (PCA view)")
plt.tight_layout()
plt.savefig("06_mining/technique_1/clusters.png")
plt.close()
print("Done")

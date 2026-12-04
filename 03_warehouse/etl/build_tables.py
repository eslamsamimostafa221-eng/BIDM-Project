from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[2]
raw, out = root / "02_data" / "raw", root / "02_data" / "cleaned"
out.mkdir(parents=True, exist_ok=True)

def read(name):
    return pd.read_csv(raw / f"{name}.csv").rename(columns=str.lower)

# Fact
fact = read("transaction_data").rename(columns={"day": "day_key"})
before = len(fact)
fact = fact[(fact["quantity"] > 0) & (fact["sales_value"] > 0)].copy()
for c in ["retail_disc", "coupon_disc", "coupon_match_disc"]:
    fact[c] = (-fact[c]).clip(lower=0)  # positive anomalies become 0
fact = fact[["household_key", "product_id", "store_id", "day_key", "basket_id",
             "quantity", "sales_value", "retail_disc", "coupon_disc",
             "coupon_match_disc"]]

# Dim_Product
product = read("product")
for c in product.select_dtypes(exclude="number"):
    product[c] = product[c].fillna("").str.strip().replace("", "Unknown")
median_qty = fact.groupby("product_id")["quantity"].median()
bulk = median_qty[median_qty > 100].index  # assumed threshold
product["is_bulk_unit"] = product["product_id"].isin(bulk).astype(int)

# Dim_Household (all households that bought)
house = pd.DataFrame({"household_key": sorted(fact["household_key"].unique())})
house = house.merge(read("hh_demographic"), on="household_key", how="left").fillna("Unknown")
campaigns = read("campaign_table").groupby("household_key")["campaign"].nunique()
coupons = read("coupon_redempt").groupby("household_key").size()
house["campaigns_count"] = house["household_key"].map(campaigns).fillna(0).astype(int)
house["coupons_redeemed"] = house["household_key"].map(coupons).fillna(0).astype(int)

# Dim_Store
store = pd.DataFrame({"store_id": sorted(fact["store_id"].unique())})

fact.to_csv(out / "fact_sales.csv", index=False)
product.to_csv(out / "dim_product.csv", index=False)
house.to_csv(out / "dim_household.csv", index=False)
store.to_csv(out / "dim_store.csv", index=False)

print("Removed rows:", before - len(fact))
print("Fact:", len(fact), "Products:", len(product), "Households:", len(house), "Stores:", len(store))
print("Unmatched products:", (~fact["product_id"].isin(product["product_id"])).sum())
print(product[product["is_bulk_unit"] == 1][["department", "commodity_desc"]].value_counts())
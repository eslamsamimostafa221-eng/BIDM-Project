from pathlib import Path
import pandas as pd

raw = Path(__file__).parent / "raw"
t = pd.read_csv(raw / "transaction_data.csv")

print("Duplicates:", t.duplicated().sum())
print("Households:", t["household_key"].nunique())
print("Quantity <= 0:", (t["QUANTITY"] <= 0).sum())
print("Sales <= 0:", (t["SALES_VALUE"] <= 0).sum())
print(t[["QUANTITY", "SALES_VALUE", "RETAIL_DISC", "COUPON_DISC", "COUPON_MATCH_DISC", "DAY", "WEEK_NO"]].describe().T.to_string())
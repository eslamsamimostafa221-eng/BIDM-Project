from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[2]
out = root / "02_data" / "cleaned"
out.mkdir(parents=True, exist_ok=True)

START = pd.Timestamp("2024-01-01")  # assumed date for DAY 1

t = pd.read_csv(root / "02_data" / "raw" / "transaction_data.csv",
                usecols=["DAY", "WEEK_NO"])
dim = (t.drop_duplicates("DAY").sort_values("DAY")
        .rename(columns={"DAY": "day_key", "WEEK_NO": "week_no"}))

dim["date"] = START + pd.to_timedelta(dim["day_key"] - 1, unit="D")
dim["day_name"] = dim["date"].dt.day_name()
dim["month_no"] = dim["date"].dt.month
dim["month_name"] = dim["date"].dt.month_name()
dim["quarter_no"] = dim["date"].dt.quarter
dim["year_no"] = dim["date"].dt.year

dim.to_csv(out / "dim_time.csv", index=False)
print(len(dim), dim["date"].min().date(), dim["date"].max().date())
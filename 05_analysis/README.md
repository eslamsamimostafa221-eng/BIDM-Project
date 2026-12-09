# Phase 4: Data Analysis (Python)

Exploratory analysis of the warehouse (`03_warehouse/dunnhumby_dw.db`) with Python (pandas, matplotlib).

## Scripts
| File | Purpose |
|---|---|
| `kpis.py` | Calculates the business KPIs and saves them to `kpis.csv`. |
| `analysis.py` | Monthly trend, top departments, basket distribution, day part, income, and household features for mining. |

Run from the project root:

```
python 05_analysis/kpis.py
python 05_analysis/analysis.py
```

## Analysis period
- Section 1 of `analysis.py` (monthly summary) uses ALL data on purpose, to show the warm-up effect (Jan-Apr 2024) and the incomplete Dec 2025.
- Sections 2-5 (departments, baskets, day part, income) and the KPIs use the analysis window: **May 2024 - Nov 2025** (`Dim_Date.in_analysis_window = 1`, view `v_sales_window`).
- Household features (RFM) use the full period and feed the clustering in `06_mining`.

## KPIs (analysis window)
| KPI | Value |
|---|---|
| Total Sales | 7,202,761.93 |
| Average Basket Value | 29.44 |
| Purchase Frequency (baskets per household) | 98.23 |
| Coupon Redemption Rate | 27.40% |
| Discount Rate | 17.53% |
| Total Discount | 1,262,717.60 |
| Baskets | 244,685 |
| Active Households | 2,491 |
| Coupons Redeemed | 2,317 |

These values match the Power BI dashboard cards.

## Outputs
| File | Content |
|---|---|
| `kpis.csv` | KPI table above. |
| `monthly_summary.csv`, `monthly_sales.png`, `active_households.png` | Monthly sales, active households and baskets (all data). |
| `top_departments.csv`, `top_departments.png` | Top 10 departments by sales. |
| `basket_distribution.png` | Distribution of basket value (0 to 150). |
| `sales_by_day_part.csv` | Sales by part of the day. |
| `spending_by_income.csv` | Spending by income group (households with demographics only). |
| `../02_data/cleaned/household_features.csv` | Recency, frequency, monetary, discounts and coupons per household (input of the clustering). |

## Main findings
1. **The growth from 2024 to 2025 is mostly a data artifact.** Active households grow from 538 (Jan 2024) to about 2,000 (May 2024) and then stay flat. Dec 2025 has only 4,359 baskets (a normal month has 12,000-13,000). After removing these periods, the real growth is about **7%** (May-Nov 2025 vs May-Nov 2024: 2.75M vs 2.56M).
2. **Sales are concentrated in few departments.** GROCERY is 52% of the top-10 sales (3.65M), followed by DRUG GM (13.5%), KIOSK-GAS (7.2%), PRODUCE (7.1%) and MEAT (7.0%). The percentages are shares of the top-10 total, not of all sales.
3. **Basket value is right-skewed.** Mean 29.44, median 17.44, maximum 961.49. Most baskets are small, a few are very large.
4. **Afternoon and evening are the busiest.** Afternoon 40.9%, Evening 33.8%, Morning 16.5%, Night 8.8% of sales.
5. **Income and spending.** Spending per household is highest for the 250K+ group (9,719) and lowest for the 15-24K group (3,676), but the relation is not linear. Only 801 of 2,500 households have demographics, so this result is indicative only.

## Limitations
- No cost or profit data, so only sales and discounts are analysed.
- The source has relative day numbers only. Calendar dates are assumed (day 1 = 2024-01-01).
- Demographics cover only 801 of 2,500 households.
- See `docs/report/data_limitations.md` for the full list.

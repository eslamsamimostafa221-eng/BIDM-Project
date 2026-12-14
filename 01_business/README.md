# 01 Business

Stage 1 of the project: the business problem, the questions we answer and the KPIs we track.

## Business problem

The retailer wants to understand who its customers are, which of them drive sales, and whether coupons
and campaigns are reaching the right households.

The data is the dunnhumby "The Complete Journey" dataset: about 2,500 households with their transactions,
products, coupons, campaigns and (for some households) demographics.

## Business questions

1. How do sales, baskets and discounts change over time and across departments?
2. Which households are the most valuable, and how do they behave differently from the rest?
3. Are coupons and campaigns reaching the households that respond to them?
4. Which products are bought together, and can that support cross-selling?

## KPIs

Values are calculated on the analysis window (1 May 2024 to 30 Nov 2025) by `05_analysis/kpis.py`.

| KPI | Definition | Value |
| --- | --- | --- |
| Total sales | Sum of sales value after discounts | 7,202,761.93 |
| Average basket value | Total sales / number of baskets | 29.44 |
| Purchase frequency | Baskets / active households | 98.23 |
| Coupon redemption rate | Coupons redeemed / coupons issued | 27.40% |
| Discount rate | Total discount / (sales + discount) | 17.53% |
| Total discount | Sum of all discounts given | 1,262,717.60 |
| Baskets | Distinct baskets | 244,685 |
| Active households | Households with at least one purchase | 2,491 |
| Coupons redeemed | Redemption records in the window | 2,317 |

## Analysis window

January to April 2024 is a warm-up (the data starts sparse) and December 2025 is incomplete, so both are
excluded. Every KPI, model and dashboard in this project uses 1 May 2024 to 30 Nov 2025.

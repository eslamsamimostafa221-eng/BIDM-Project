# Phase 7: Results and Recommendations

Analysis period: May 2024 - Nov 2025 (2,491 active households, 244,685 baskets, total sales 7.20M).
Sources: `05_analysis`, `06_mining/technique_1` (K-Means), `06_mining/technique_2` (association rules), and the two dashboards in `07_dashboards`.

## 1. Business KPIs
| KPI | Value |
|---|---|
| Total Sales | 7,202,761.93 |
| Average Basket Value | 29.44 |
| Purchase Frequency (baskets per household) | 98.23 |
| Discount Rate | 17.53% |
| Coupon Redemption Rate (targeted households that redeemed) | 27.40% |

## 2. Customer segments (K-Means, 3 clusters)
| Segment | Households | Share of households | Share of sales | Avg sales per household | Frequency (baskets) | Avg basket | Days since last purchase | Coupons per household |
|---|---|---|---|---|---|---|---|---|
| Loyal high spenders | 326 | 13.1% | 30.5% | 6,740 | 179 | 43.40 | 5.8 | 6.73 |
| Regular | 1,562 | 62.7% | 66.0% | 3,044 | 111 | 32.49 | 10.4 | 0.08 |
| Drifting | 603 | 24.2% | 3.5% | 417 | 22 | 24.25 | 68.9 | 0.00 |

Main results:
- **13% of the households bring 30% of the sales.** A loyal household spends about 2.2 times more than a regular one.
- **Coupons go almost only to the loyal group.** Loyal households redeemed about 95% of all coupons (about 2,190 of 2,320), regular households about 5%, drifting households none.
- **The drifting group is large but small in value.** 603 households (24%) buy rarely, last bought about 69 days ago on average, and never used a coupon. They bring only 3.5% of the sales.
- The discount share is similar in all segments (18-20% of the sales value), so the difference is in behaviour, not in the discount level.

## 3. Campaigns
- Three large campaigns reached about 1,100 households each, with redemption rates of about 15% to 19%.
- The other campaigns are much smaller (under 400 households) and their redemption rates vary widely (about 2% to 17%).
- Overall, 27.4% of the targeted households redeemed at least one coupon.

## 4. Products bought together (association rules, pair-wise)
| If the household buys | It also buys | Support | Confidence | Lift |
|---|---|---|---|---|
| Dry noodles / pasta | Pasta sauce | 3.27% | 45.97% | 7.72 |
| Cheeses | Deli meats | 3.64% | 63.27% | 7.39 |
| Frozen bread / dough | Pasta sauce | 1.25% | 34.41% | 5.78 |
| Paper towels | Bath tissues | 1.90% | 37.01% | 5.49 |
| Peppers | Onions | 1.75% | 42.24% | 5.36 |
| Soup | Vegetables (shelf stable) | 4.05% | 33.48% | 2.89 |
| Frozen pizza | Frozen meat / meat dinners | 3.65% | 32.02% | 2.86 |

A lift above 1 means the products are bought together more often than by chance. The strongest rules are natural meal and household bundles.

## 5. Recommendations
1. **Protect the loyal group (13% of households, 30% of sales).** Offer loyalty rewards and early access instead of only coupons. Because they already redeem almost all coupons, test with a control group whether they would buy anyway, to avoid paying discounts for purchases that would happen without them.
2. **Grow the regular group (63% of households, 66% of sales).** They hardly receive coupons (0.08 per household) and have the biggest room to grow: a basket of 32.49 against 43.40 for loyal households. Target them with campaigns that raise the basket size and the visit frequency. Illustration only (not a forecast): if 100 regular households reached the average spending of the loyal group, the sales would grow by about 370K, which is about 5% of the total.
3. **Run a win-back campaign for the drifting group (603 households).** They were never reached by coupons. Start with a small test and a control group, and measure the return rate before spending more.
4. **Use the product rules for bundles and shelf placement.** Examples: pasta with sauce, cheese with deli meats, soup with shelf-stable vegetables, frozen pizza with frozen meals, paper towels with bath tissues. Use them for joint promotions, shelf placement and "frequently bought together" suggestions.
5. **Focus on the campaigns that work.** Study what the three large campaigns with 15-19% redemption have in common, and review the small campaigns with a very low redemption rate.

## 6. Limitations
- **Association is not causation.** The rules and the coupon figures show patterns, not the effect of a coupon or a campaign. Only a test with a control group can measure the effect.
- **"Drifting" does not mean lost customers.** It describes low and old activity inside the analysis period.
- **No cost or profit data.** The recommendations are based on sales and discounts only.
- **Assumed calendar.** The source has relative day numbers only, so dates are assumed (day 1 = 2024-01-01).
- **Demographics cover only 801 of 2,500 households**, so they were not used for the segments.
- The segments describe the behaviour in May 2024 - Nov 2025 and should be recalculated with new data.

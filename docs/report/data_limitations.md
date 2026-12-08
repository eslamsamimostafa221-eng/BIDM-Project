# Data Limitations

The dataset is dunnhumby "The Complete Journey": 2,595,732 transaction rows for 2,500 households. The table below lists each limitation, what it affects, and how we handled it.

| # | Limitation | Impact | Status | How we handled it |
|---|---|---|---|---|
| 1 | Warm-up period at the start of the data (January to April 2024: January sales are about 58 thousand against about 360-410 thousand later) | Makes year-over-year growth look much larger than it is | Mitigated | Time comparisons use only 1 May 2024 to 30 November 2025 (`in_analysis_window` flag and `v_sales_window` view). On this window, growth is about 7%. |
| 2 | December 2025 is incomplete (only 11 days) | Understates Q4 2025 | Mitigated | Excluded from the analysis window. |
| 3 | No real dates: the source has only day numbers (1 to 711) | Holidays, seasons and weekdays cannot be analyzed | Accepted | We assumed DAY 1 = 2024-01-01 to build a calendar. All conclusions are relative; none are drawn about holidays or weekdays. |
| 4 | Demographics exist for only 801 of 2,500 households (32%) | Income and age analysis covers a subset and may be biased | Mitigated | `has_demographics` flag. Demographic analysis is limited to these households and clearly labeled. Other households are marked `Unknown`, not removed. |
| 5 | No cost or profit data | Profitability cannot be measured | Accepted | All KPIs are based on sales value. |
| 6 | Coupon redemptions are rare (2,318 records; most households never redeem) | Coupon-related results are less reliable | Accepted | Coupon conclusions are stated cautiously and described as indicative. |
| 7 | Extreme values: very large quantities (up to 89,638, mostly fuel and miscellaneous items), zero or negative quantity and sales, positive discount anomalies | Distorts averages and quantity-based measures | Solved | Rows with quantity or sales <= 0 removed (18,917 rows); discount anomalies set to 0; products with a median quantity above 100 flagged `is_bulk_unit`. |
| 8 | Stores are identified by number only | No geographic or store-level analysis | Accepted | Store analysis is not included. |
| 9 | The data is historical and covers one retailer | Findings may not describe the current market | Accepted | Stated as a limitation in the report. |

## Summary
- **Solved:** 7
- **Mitigated:** 1, 2, 4
- **Accepted (cannot be fixed, documented only):** 3, 5, 6, 8, 9

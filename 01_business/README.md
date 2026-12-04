# Phase 1: Business Problem

## Problem Statement
The retailer spends on marketing campaigns and coupons but does not know which customers respond to them, or which customers are starting to buy less.

## Stakeholders
- Marketing Manager
- Sales Manager
- Category (Department) Managers

## Analysis Objectives
1. Segment households by purchasing behavior (Clustering).
2. Measure the impact of campaigns and coupons.
3. Identify products that are frequently bought together (Association Rules).

## KPIs
| KPI | Calculation |
|---|---|
| Total Sales | Sum of SALES_VALUE |
| Average Basket Value | Total Sales / number of distinct baskets |
| Purchase Frequency | Number of distinct baskets / number of households |
| Coupon Redemption Rate | Targeted households that redeemed a coupon / households targeted by campaigns |
| Discount Rate | Sum of absolute discount values / Total Sales |

## Data Limitations
- No cost or profit data.
- Dates are relative numbers (DAY, WEEK_NO), not real calendar dates.
- Demographic data covers only some households.


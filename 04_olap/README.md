# Phase 3: OLAP

## Operations
Implemented in `olap.py`:
- **Slice:** sales for 2025 only.
- **Dice:** 2025, Grocery and Produce, evening only.
- **Roll-Up:** month to quarter to year.
- **Drill-Down:** department to commodity.
- **Pivot:** departments as rows, years as columns.

## Server Type: ROLAP
We adopted ROLAP because the warehouse is stored in relational tables (SQLite). OLAP operations are executed as SQL queries directly on the fact and dimension tables, without building precomputed cubes. This avoids extra storage and tools, keeps detail-level data available, and suits our data size (about 2.6 million rows). The trade-off is slower queries than MOLAP.

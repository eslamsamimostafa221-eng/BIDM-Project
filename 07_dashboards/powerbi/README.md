# Power BI Dashboard

## Files
- `bidm_dashboard.pbix`: the dashboard used in the presentation.
- `bidm_dashboard_warehouse.pbix`: the version connected directly to the SQLite warehouse (ODBC).

## Data source
The warehouse is `03_warehouse/dunnhumby_dw.db` (SQLite). To refresh the data in
`bidm_dashboard_warehouse.pbix`, install the SQLite3 ODBC driver (64-bit),
create an ODBC DSN that points to the .db file, then use Home > Refresh.

## Notes
- Analysis period: May 2024 - Nov 2025 (`Dim_Date.in_analysis_window = 1`).
  Jan-Apr 2024 (warm-up) and Dec 2025 (incomplete) are excluded.
- The association rules table comes from `06_mining/technique_2/rules.csv`.



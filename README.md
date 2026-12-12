# BIDM Project: Dunnhumby Retail Analytics

Business Intelligence and Data Mining project on the dunnhumby "The Complete Journey" dataset.
It covers a data warehouse, OLAP, Python analysis, data mining and two dashboards.

## Main results

Analysis window: 1 May 2024 to 30 November 2025.

| KPI | Value |
| --- | --- |
| Total sales | 7,202,761.93 |
| Average basket value | 29.44 |
| Purchase frequency | 98.23 |
| Coupon redemption rate | 27.40% |
| Discount rate | 17.53% |
| Active households | 2,491 |

K-Means found three household segments: Loyal high spenders (13.1% of households, 30.5% of sales),
Regular (62.7%, 66.0%) and Drifting (24.2%, 3.5%).
The full explanation is in the Project Documentation Report.

## Folder structure

| Folder | Content |
| --- | --- |
| `01_business` | Business problem and KPI definitions |
| `02_data` | Raw data (`raw/`) and cleaned data (`cleaned/`) |
| `03_warehouse` | SQLite warehouse and ETL scripts (`etl/`) |
| `04_olap` | `olap.py` and its results |
| `05_analysis` | `kpis.py` and `analysis.py` |
| `06_mining` | `technique_1` (K-Means) and `technique_2` (association rules) |
| `07_dashboards` | Streamlit app and Power BI reports |
| `08_insights` | Business insights |

## How to run

Install the packages:

```
pip install pandas numpy matplotlib scikit-learn streamlit plotly
```

Put the raw dunnhumby CSV files in `02_data/raw/`, then run these from the project root, in this order:

```
python 03_warehouse/etl/dim_time.py
python 03_warehouse/etl/build_tables.py
python 03_warehouse/etl/load_dw.py
python 03_warehouse/etl/add_flags.py
python 06_mining/technique_1/clustering.py
python 03_warehouse/etl/add_extras.py
python 04_olap/olap.py
python 05_analysis/kpis.py
python 05_analysis/analysis.py
python 06_mining/technique_2/association_rules.py
```

Clustering runs before `add_extras.py` because that script writes the segments into the warehouse.

Start the Python dashboard:

```
streamlit run 07_dashboards/streamlit/app.py
```

## Power BI

The reports are in `07_dashboards/powerbi/`:

- `bidm_dashboard_warehouse.pbix` connects to the warehouse through an ODBC driver for SQLite.
- `bidm_dashboard.pbix` uses an imported copy of the data. Its figures differ from the warehouse by less than 0.5%.

## Notes

- The database file `03_warehouse/dunnhumby_dw.db` is not in this repository because of its size.
  It is delivered separately. Without it, rebuild it with the ETL scripts above.
- The dataset has day numbers, not dates. We assumed day 1 is 2024-01-01.

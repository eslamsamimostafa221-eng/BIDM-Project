<h1 align="center">Dunnhumby Retail Analytics</h1>
<p align="center"><b>Business Intelligence and Data Mining project on the dunnhumby "The Complete Journey" dataset</b></p>
<p align="center">Data Warehouse · OLAP · Python Analysis · K-Means · Association Rules · Streamlit · Power BI</p>
<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue">
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white">
  <img src="https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white">
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white">
  <img src="https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white">
  <img src="https://img.shields.io/badge/PowerBI-F2C811?logo=powerbi&logoColor=black">
</p>

---

## Table of Contents
- [Overview](#overview)
- [Main Results](#main-results)
- [Architecture](#architecture)
- [Repository Structure](#repository-structure)
- [Tech Stack](#tech-stack)
- [Dataset](#dataset)
- [Screenshots](#screenshots)
- [Setup Guide](#setup-guide)
- [Key Design Decisions](#key-design-decisions)
- [Team](#team)

---

## Overview

This project turns the raw dunnhumby retail data into business insight. It builds a data warehouse,
runs OLAP queries, analyses the data in Python, segments customers with K-Means, mines product
associations, and presents the results in two dashboards: one in Python (Streamlit) and one in Power BI.

**Questions it answers for the retailer:**
- How do sales, baskets and discounts change over time and by department?
- Which households are the most valuable, and how do they behave differently?
- Are coupons and campaigns reaching the households that respond to them?
- Which products are bought together, and can that support cross-selling?

---

## Main Results

All figures are calculated on the analysis window, 1 May 2024 to 30 Nov 2025.

| KPI | Value |
| --- | --- |
| Total sales | 7,202,761.93 |
| Average basket value | 29.44 |
| Purchase frequency (baskets per household) | 98.23 |
| Coupon redemption rate | 27.40% |
| Discount rate | 17.53% |
| Baskets | 244,685 |
| Active households | 2,491 |

K-Means found three household segments (silhouette score 0.294):

| Segment | Households | Share of sales | Coupons per household |
| --- | --- | --- | --- |
| Loyal high spenders | 326 (13.1%) | 30.5% | 6.73 |
| Regular | 1,562 (62.7%) | 66.0% | 0.08 |
| Drifting | 603 (24.2%) | 3.5% | 0.00 |

About 95% of coupon redemptions go to the Loyal segment. The strongest basket rules link pasta with
pasta sauce (lift 7.72) and cheeses with deli meats (lift 7.39).

---

## Architecture

The warehouse is a SQLite database with a **galaxy (fact constellation) schema**: three fact tables
share six dimensions. Every OLAP query, analysis, model and dashboard reads from it (ROLAP).

<img src="./docs/screenshots/galaxy_schema.png" alt="Galaxy schema" width="900">

```
Raw CSV files  ->  ETL (clean, load, flag)  ->  SQLite warehouse  ->  OLAP / Analysis / Mining
                                                       |
                                                       +->  Streamlit dashboard
                                                       +->  Power BI dashboard
```

---

## Repository Structure

| Folder | Contents |
| --- | --- |
| `01_business` | Business problem and KPI definitions |
| `02_data` | Raw data (`raw/`) and cleaned data (`cleaned/`) |
| `03_warehouse` | The SQLite warehouse and the ETL scripts (`etl/`) |
| `04_olap` | `olap.py` and its result files (slice, dice, roll-up, drill-down, pivot) |
| `05_analysis` | `kpis.py` and `analysis.py` |
| `06_mining` | `technique_1` (K-Means clustering) and `technique_2` (association rules) |
| `07_dashboards` | Streamlit app (`streamlit/`) and Power BI reports (`powerbi/`) |
| `docs` | Project Documentation Report, data limitations and screenshots |

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Storage | SQLite (galaxy schema, ROLAP) |
| ETL and analysis | Python, pandas, numpy |
| Data mining | scikit-learn (K-Means), pair-wise association rules |
| Python dashboard | Streamlit, Plotly |
| BI dashboard | Power BI (ODBC connection to SQLite) |

---

## Dataset

The dunnhumby "The Complete Journey" dataset covers about 2,500 households.

- **Source:** [Dunnhumby – The Complete Journey (Kaggle)](https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey)
- **Download (Drive):** https://drive.google.com/drive/folders/1JP2fnwrEF_DO3mQEKJ8erlkczrb6y-5b?usp=sharing

| Table in the warehouse | Rows | Content |
| --- | --- | --- |
| `Fact_Sales` | 2,576,815 | One product line in a basket: sales value and discounts |
| `Fact_Coupon_Redemption` | 2,318 | Coupons redeemed by households |
| `Fact_Campaign_Targeting` | 7,208 | Households targeted by each campaign |
| `Dim_Household` | 2,500 | Demographics and customer segment |
| `Dim_Product` | 92,353 | Department, commodity, bulk-unit flag |
| `Dim_Date` | 711 | Calendar and analysis-window flag |
| `Dim_Time` | 24 | Hour and day part |
| `Dim_Store` | 581 | Store |
| `Dim_Campaign` | 30 | Campaign |

The raw data has day numbers, not dates. We assumed day 1 is 2024-01-01.

---

## Screenshots

### Python dashboard (Streamlit)

<img src="./docs/screenshots/streamlit_overview.png" alt="Streamlit Overview" width="800">

*Overview: eight KPI cards, monthly sales and the top departments.*

<img src="./docs/screenshots/streamlit_customers.png" alt="Streamlit Customers" width="800">

*Customers: households, sales and coupons by segment.*

<img src="./docs/screenshots/streamlit_campaigns.png" alt="Streamlit Campaigns" width="800">

*Campaigns: reach against redemption rate for each campaign.*

<img src="./docs/screenshots/streamlit_basket_rules.png" alt="Streamlit Basket Rules" width="800">

*Basket Rules: association rules with a minimum-lift slider.*

### Power BI dashboard

<img src="./docs/screenshots/powerbi_team_report.png" alt="Power BI report" width="800">

*Power BI report filtered to the analysis window.*

### Data mining

<img src="./docs/screenshots/choose_k.png" alt="Choosing k" width="700">

*Elbow and silhouette scores: the silhouette is highest at k = 3.*

<img src="./docs/screenshots/clusters.png" alt="Household clusters" width="500">

*The three household clusters in a two-dimensional PCA view.*

<img src="./docs/screenshots/top_rules.png" alt="Top association rules" width="700">

*Top 10 association rules by lift.*

---

## Setup Guide

**Prerequisites:** Python 3.11 or newer.

1. Clone the repository and create a virtual environment:
   ```bash
   git clone <repository-url>
   cd BIDM-Project
   python -m venv .venv
   .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
   pip install pandas numpy matplotlib scikit-learn streamlit plotly
   ```
2. Download the raw dunnhumby CSV files (see [Dataset](#dataset)) and put them in `02_data/raw/`.
3. Build the warehouse and run the analysis. Run these from the project root, in this order:
   ```bash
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
   The clustering runs before `add_extras.py` because that script writes the segments into the warehouse.
4. Start the Python dashboard:
   ```bash
   streamlit run 07_dashboards/streamlit/app.py
   ```
   Then open **http://localhost:8501/** in your browser.
5. Power BI: open the `.pbix` file in `07_dashboards/powerbi/`.
   - `bidm_dashboard_warehouse.pbix` connects to the warehouse through an ODBC driver for SQLite.
     Install the SQLite ODBC driver, create a data source for `03_warehouse/dunnhumby_dw.db`, then refresh.
   - `bidm_dashboard.pbix` holds an imported copy of the data and needs no connection.

> The database file `03_warehouse/dunnhumby_dw.db` is not stored in this repository because of its size.
> It is delivered separately, or you can rebuild it with step 3.

---

## Key Design Decisions

- **Galaxy schema, not a single star.** Sales, coupon redemptions and campaign targeting have different
  grains, so each has its own fact table, and they share the same dimensions.
- **ROLAP on SQLite.** The data is already relational, no cube is needed, and Python and Power BI can
  read the same file directly.
- **An analysis window.** January to April 2024 is a warm-up (the data starts sparse) and December 2025 is
  incomplete. Both are excluded, so every KPI, model and dashboard uses 1 May 2024 to 30 Nov 2025.
- **One source of truth.** A view, `v_sales_window`, gives the KPIs, the clustering and both dashboards
  the same numbers.
- **K-Means with k = 3.** We tested k = 2 to 8, considered 3 to 6 only, and picked the best silhouette score.
- **Association is not causation.** The basket rules show what is bought together, not why, so we
  recommend testing them before a roll-out.

---

## Team

<!-- Add team member names and roles here -->
1. Islam Samir Mostafa <br/>
2. Ahmed Mohamed Ibrahim Shabat <br/>
3. Mohamed Sami Mohamed <br/>
4. Mohamed Ezzat Ali <br/>
5. Moez El-Din Ahmed Mohamed <br/>
6. Ali Mohamed Ali <br/>
7. Abdelrahman Ahmed Nour El-Din <br/>
8. Nagah Mohamed Nagah <br/>

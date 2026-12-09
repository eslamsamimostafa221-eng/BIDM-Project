import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------- setup ----------
root = Path(__file__).resolve().parents[2]
db_path = root / "03_warehouse" / "dunnhumby_dw.db"
rules_path = root / "06_mining" / "technique_2" / "rules.csv"

st.set_page_config(page_title="Dunnhumby Retail Dashboard", layout="wide")

# ---------- colors (white and red theme) ----------
RED = "#C8102E"
DARK_RED = "#8B0A1E"
LIGHT_RED = "#F08A96"
GRAY = "#8A8A8A"
segment_colors = {
    "Loyal high spenders": RED,
    "Regular": LIGHT_RED,
    "Drifting": GRAY,
    "No purchases in window": "#D9D9D9",
}

# small css to make the page look cleaner
st.markdown(f"""
<style>
.stApp {{ background-color: #FFFFFF; }}
section[data-testid="stSidebar"] {{ background-color: #FDF0F1; }}
footer {{ visibility: hidden; }}
.banner {{ background: linear-gradient(90deg, {DARK_RED}, {RED}); padding: 20px 28px;
          border-radius: 12px; margin-bottom: 18px; }}
.banner h1 {{ color: #FFFFFF !important; margin: 0; padding: 0; font-size: 2rem; }}
.banner p {{ color: #FBD5D9; margin: 4px 0 0 0; font-size: 0.95rem; }}
div[data-testid="stMetric"] {{ background: #FFFFFF; border: 1px solid #EEE9E9;
          border-left: 6px solid {RED}; padding: 14px 18px; border-radius: 10px;
          box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
div[data-testid="stMetricValue"] {{ color: {RED}; }}
div[data-testid="stMetricLabel"] p {{ color: #555555; font-weight: 600; }}
button[data-baseweb="tab"] p {{ font-size: 1.05rem; font-weight: 600; }}
</style>
""", unsafe_allow_html=True)


def style(fig):
    # same look for all the charts
    fig.update_layout(
        template="plotly_white",
        font=dict(color="#333333"),
        title_font=dict(size=18, color=DARK_RED),
        margin=dict(l=10, r=10, t=55, b=10),
        legend_title_text="",
    )
    return fig


@st.cache_data
def run_query(sql, params=()):
    # open the warehouse, run one query, close it
    con = sqlite3.connect(db_path)
    df = pd.read_sql_query(sql, con, params=params)
    con.close()
    return df


# ---------- sidebar filters ----------
st.sidebar.header("Filters")
st.sidebar.caption("Analysis window: May 2024 - Nov 2025")

all_departments = run_query(
    "SELECT DISTINCT department FROM Dim_Product WHERE department IS NOT NULL ORDER BY department"
)["department"].tolist()

years = st.sidebar.multiselect("Year", [2024, 2025], default=[2024, 2025])
departments = st.sidebar.multiselect("Department (empty = all)", all_departments)

if len(years) == 0:
    st.warning("Please select at least one year.")
    st.stop()
if len(departments) == 0:
    departments = all_departments

# build the WHERE part of the queries from the filters
year_marks = ",".join("?" * len(years))
conditions = "d.year IN (" + year_marks + ")"
params = list(years)
if len(departments) < len(all_departments):
    dept_marks = ",".join("?" * len(departments))
    conditions += " AND p.department IN (" + dept_marks + ")"
    params += departments
params = tuple(params)

# the same FROM part is used by all the sales queries
sales_from = """
FROM v_sales_window f
JOIN Dim_Date d ON f.date_key = d.date_key
JOIN Dim_Product p ON f.product_id = p.product_id
"""

# ---------- KPIs ----------
kpi = run_query(
    "SELECT SUM(f.sales_value) AS sales, COUNT(DISTINCT f.basket_id) AS baskets, "
    "COUNT(DISTINCT f.household_key) AS households, "
    "SUM(f.retail_disc + f.coupon_disc + f.coupon_match_disc) AS discounts "
    + sales_from + " WHERE " + conditions,
    params,
).iloc[0]

sales = kpi["sales"]
baskets = kpi["baskets"]
households = kpi["households"]
discounts = kpi["discounts"]

# coupons: only the year filter applies (a coupon is not linked to a department)
coupons = run_query(
    "SELECT r.household_key FROM Fact_Coupon_Redemption r "
    "JOIN Dim_Date d ON r.date_key = d.date_key "
    "WHERE d.in_analysis_window = 1 AND d.year IN (" + year_marks + ")",
    tuple(years),
)
targeting = run_query("SELECT campaign_id, household_key FROM Fact_Campaign_Targeting")
targeted_households = set(targeting["household_key"])
redeemers = set(coupons["household_key"])
redemption_rate = 100 * len(redeemers & targeted_households) / len(targeted_households)

st.markdown("""
<div class="banner">
  <h1>Dunnhumby Retail Dashboard</h1>
  <p>Customer and campaign analytics | May 2024 - Nov 2025</p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"{sales:,.0f}")
c2.metric("Average Basket Value", f"{sales / baskets:,.2f}")
c3.metric("Purchase Frequency", f"{baskets / households:,.2f}")
c4.metric("Coupon Redemption Rate", f"{redemption_rate:.2f}%")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Baskets", f"{baskets:,.0f}")
c6.metric("Active Households", f"{households:,.0f}")
c7.metric("Total Discount", f"{discounts:,.0f}")
c8.metric("Discount Rate", f"{100 * discounts / sales:.2f}%")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Sales Overview", "Customer Segments", "Campaigns", "Association Rules"]
)

# ---------- tab 1: sales overview ----------
with tab1:
    monthly = run_query(
        "SELECT d.year, d.month, d.month_name, SUM(f.sales_value) AS sales "
        + sales_from + " WHERE " + conditions
        + " GROUP BY d.year, d.month, d.month_name ORDER BY d.year, d.month",
        params,
    )
    monthly["year"] = monthly["year"].astype(str)
    fig = px.line(monthly, x="month_name", y="sales", color="year", markers=True,
                  color_discrete_map={"2024": GRAY, "2025": RED},
                  title="Monthly Sales (May 2024 - Nov 2025)")
    fig.update_xaxes(categoryorder="array", categoryarray=[
        "January", "February", "March", "April", "May", "June", "July",
        "August", "September", "October", "November", "December"])
    fig.update_xaxes(title="")
    fig.update_yaxes(title="Sales")
    st.plotly_chart(style(fig))

    dept = run_query(
        "SELECT p.department, SUM(f.sales_value) AS sales "
        + sales_from + " WHERE " + conditions
        + " GROUP BY p.department ORDER BY sales DESC LIMIT 10",
        params,
    )
    fig = px.bar(dept, x="sales", y="department", orientation="h",
                 color_discrete_sequence=[RED], title="Top 10 Departments by Sales")
    fig.update_yaxes(autorange="reversed", title="")
    fig.update_xaxes(title="Sales")
    st.plotly_chart(style(fig))

# ---------- tab 2: customer segments ----------
with tab2:
    st.caption("Segments come from the K-Means clustering (06_mining/technique_1).")
    seg_sales = run_query(
        "SELECT h.segment, SUM(f.sales_value) AS sales, "
        "COUNT(DISTINCT f.household_key) AS households "
        + sales_from
        + " JOIN Dim_Household h ON f.household_key = h.household_key"
        + " WHERE " + conditions + " GROUP BY h.segment",
        params,
    )
    seg_coupons = run_query(
        "SELECT h.segment, COUNT(*) AS coupons "
        "FROM Fact_Coupon_Redemption r "
        "JOIN Dim_Date d ON r.date_key = d.date_key "
        "JOIN Dim_Household h ON r.household_key = h.household_key "
        "WHERE d.in_analysis_window = 1 AND d.year IN (" + year_marks + ") "
        "GROUP BY h.segment",
        tuple(years),
    )

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        fig = px.pie(seg_sales, names="segment", values="households", hole=0.5,
                     color="segment", color_discrete_map=segment_colors,
                     title="Households per Segment")
        st.plotly_chart(style(fig))
    with col_b:
        fig = px.bar(seg_sales, x="sales", y="segment", orientation="h",
                     color="segment", color_discrete_map=segment_colors,
                     title="Sales by Segment")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(title="")
        st.plotly_chart(style(fig))
    with col_c:
        fig = px.bar(seg_coupons, x="coupons", y="segment", orientation="h",
                     color="segment", color_discrete_map=segment_colors,
                     title="Coupons Redeemed by Segment")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(title="")
        st.plotly_chart(style(fig))

    seg_sales["sales_per_household"] = (seg_sales["sales"] / seg_sales["households"]).round(2)
    st.dataframe(seg_sales.sort_values("sales", ascending=False))

# ---------- tab 3: campaigns ----------
with tab3:
    # for every campaign: how many households were targeted and how many of them redeemed a coupon
    targeting["redeemed"] = targeting["household_key"].isin(redeemers)
    camp = targeting.groupby("campaign_id").agg(
        targeted_households=("household_key", "nunique"),
        redeemed_households=("redeemed", "sum"),
    ).reset_index()
    camp["redemption_rate"] = 100 * camp["redeemed_households"] / camp["targeted_households"]
    camp["campaign_id"] = camp["campaign_id"].astype(str)

    fig = px.scatter(camp, x="targeted_households", y="redemption_rate",
                     size="redeemed_households", hover_name="campaign_id",
                     color_discrete_sequence=[RED],
                     title="Campaigns: Reach vs Redemption")
    fig.update_traces(marker=dict(opacity=0.7, line=dict(width=1, color=DARK_RED)))
    fig.update_yaxes(title="Coupon Redemption Rate (%)")
    fig.update_xaxes(title="Targeted Households")
    st.plotly_chart(style(fig))
    st.dataframe(camp.sort_values("redemption_rate", ascending=False))

# ---------- tab 4: association rules ----------
with tab4:
    st.caption("Rules come from 06_mining/technique_2 (association rules, pair-wise).")
    rules = pd.read_csv(rules_path)
    min_lift = st.slider("Minimum lift", 1.0, float(rules["lift"].max()), 2.0)
    shown = rules[rules["lift"] >= min_lift].sort_values("lift", ascending=False).copy()
    shown["support %"] = (shown["support"] * 100).round(2)
    shown["confidence %"] = (shown["confidence"] * 100).round(2)
    shown["lift"] = shown["lift"].round(2)
    st.dataframe(shown[["if_buy", "then_buy", "support %", "confidence %", "lift"]],
                 hide_index=True)
    st.caption("Association is not causation: these rules show products bought together, not why.")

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
PALE_RED = "#FBE3E6"
CHARCOAL = "#2B2D42"
SLATE = "#8D99AE"
BACKGROUND = "#FAF4F3"
segment_colors = {
    "Loyal high spenders": RED,
    "Regular": LIGHT_RED,
    "Drifting": CHARCOAL,
    "No purchases in window": "#C9CED8",
}

# css: red side bar, rounded white cards, navigation buttons
st.markdown(f"""
<style>
.stApp {{ background-color: {BACKGROUND}; color: {CHARCOAL}; }}
.block-container {{ padding: 2.5rem 2.5rem 4rem 2.5rem; max-width: 1600px; }}
div[data-testid="stHorizontalBlock"] {{ gap: 1.4rem !important; flex-wrap: nowrap; }}
div[data-testid="stColumn"], div[data-testid="column"] {{ min-width: 0 !important; }}
div[data-testid="stVerticalBlock"] {{ gap: 1.6rem !important; }}
footer {{ visibility: hidden; }}

/* side bar */
section[data-testid="stSidebar"] > div:first-child {{
    background: linear-gradient(180deg, {DARK_RED}, {RED});
}}
section[data-testid="stSidebar"] label p,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{ color: #F9D3D8 !important; }}
section[data-testid="stSidebar"] [data-baseweb="select"] * {{ color: #262626 !important; }}
section[data-testid="stSidebar"] span[data-baseweb="tag"] {{ background-color: {PALE_RED} !important; }}
section[data-testid="stSidebar"] span[data-baseweb="tag"] * {{ color: {RED} !important; }}
section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,0.3); }}

/* navigation buttons (radio in the side bar) */
section[data-testid="stSidebar"] div[role="radiogroup"] label {{
    background: rgba(255,255,255,0.14); border-radius: 12px;
    padding: 10px 14px; margin-bottom: 8px; width: 100%;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{ background: rgba(255,255,255,0.28); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{ display: none; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child {{ display: none; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{ background: #FFFFFF; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {{ color: {RED} !important; font-weight: 700; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label p {{ font-size: 1.05rem; font-weight: 600; }}

/* header */
.banner {{ background: linear-gradient(90deg, {DARK_RED}, {RED}); padding: 28px 34px;
          border-radius: 18px; margin-bottom: 10px; }}
.banner h1 {{ color: #FFFFFF !important; margin: 0; padding: 0; font-size: 2rem; }}
.banner p {{ color: #FBD5D9; margin: 4px 0 0 0; font-size: 0.95rem; }}

/* kpi cards */
.kpi {{ background: #FFFFFF; border: 1px solid #EADFE0; border-radius: 18px;
        padding: 20px 26px; box-shadow: 0 2px 10px rgba(43,45,66,0.08);
        display: flex; justify-content: space-between; align-items: center;
        height: 125px; margin-bottom: 22px; }}
.kpi .label {{ color: {CHARCOAL}; font-size: 0.95rem; font-weight: 600; opacity: 0.8; }}
.kpi .value {{ color: {RED}; font-size: 2.1rem; font-weight: 700; line-height: 1.2; }}
.kpi .spark {{ width: 48%; }}

/* chart cards */
div[data-testid="stPlotlyChart"] {{ background: #FFFFFF; border: 1px solid #EADFE0;
        border-radius: 18px; padding: 0; overflow: hidden; box-shadow: 0 2px 10px rgba(43,45,66,0.08); }}
</style>
""", unsafe_allow_html=True)


def style(fig):
    # same look for all the charts
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color=CHARCOAL),
        title_font=dict(size=18, color=CHARCOAL),
        margin=dict(l=24, r=28, t=64, b=24),
        legend_title_text="",
    )
    if fig.layout.title.text:
        fig.update_layout(title_text="<b>" + fig.layout.title.text + "</b>")
    return fig


def short(x):
    # 7202761.9 -> 7.20M, 244685 -> 245K
    if abs(x) >= 1_000_000:
        return f"{x / 1_000_000:.2f}M"
    if abs(x) >= 100_000:
        return f"{x / 1_000:,.0f}K"
    return f"{x:,.0f}"


def sparkline(values):
    # a small line chart drawn as svg, so it works in every streamlit version
    if len(values) < 2:
        return ""
    width, height = 160, 56
    low, high = min(values), max(values)
    span = (high - low) or 1
    points = []
    for i, v in enumerate(values):
        x = 2 + i * (width - 4) / (len(values) - 1)
        y = height - 6 - (v - low) / span * (height - 12)
        points.append(f"{x:.1f},{y:.1f}")
    line = " ".join(points)
    area = f"2,{height} " + line + f" {width - 2},{height}"
    return (f'<svg viewBox="0 0 {width} {height}" width="100%" height="{height}" preserveAspectRatio="none">'
            f'<polygon points="{area}" fill="{PALE_RED}"/>'
            f'<polyline points="{line}" fill="none" stroke="{RED}" stroke-width="2.5"/></svg>')


def kpi_card(label, value, series=None):
    spark = sparkline(series) if series is not None else ""
    return (f'<div class="kpi"><div><div class="label">{label}</div>'
            f'<div class="value">{value}</div></div><div class="spark">{spark}</div></div>')


@st.cache_data
def run_query(sql, params=()):
    # open the warehouse, run one query, close it
    con = sqlite3.connect(db_path)
    df = pd.read_sql_query(sql, con, params=params)
    con.close()
    return df


# ---------- side bar: navigation and filters ----------
st.sidebar.markdown("## Dunnhumby")
page = st.sidebar.radio(
    "Navigate",
    ["🏠  Overview", "👥  Customers", "🎯  Campaigns", "🧺  Basket Rules"],
    label_visibility="collapsed",
)
st.sidebar.markdown("---")
st.sidebar.markdown("### Filters")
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

# ---------- data used in several pages ----------
kpi = run_query(
    "SELECT SUM(f.sales_value) AS sales, COUNT(DISTINCT f.basket_id) AS baskets, "
    "COUNT(DISTINCT f.household_key) AS households, "
    "SUM(f.retail_disc + f.coupon_disc + f.coupon_match_disc) AS discounts "
    + sales_from + " WHERE " + conditions,
    params,
).iloc[0]
sales, baskets, households, discounts = kpi["sales"], kpi["baskets"], kpi["households"], kpi["discounts"]

# monthly numbers (also used for the small lines inside the kpi cards)
monthly = run_query(
    "SELECT d.year, d.month, d.month_name, SUM(f.sales_value) AS sales, "
    "COUNT(DISTINCT f.basket_id) AS baskets, COUNT(DISTINCT f.household_key) AS households, "
    "SUM(f.retail_disc + f.coupon_disc + f.coupon_match_disc) AS discounts "
    + sales_from + " WHERE " + conditions
    + " GROUP BY d.year, d.month, d.month_name ORDER BY d.year, d.month",
    params,
)

# coupons: only the year filter applies (a coupon is not linked to a department)
coupons = run_query(
    "SELECT r.household_key FROM Fact_Coupon_Redemption r "
    "JOIN Dim_Date d ON r.date_key = d.date_key "
    "WHERE d.in_analysis_window = 1 AND d.year IN (" + year_marks + ")",
    tuple(years),
)
targeting = run_query("SELECT DISTINCT campaign_id, household_key FROM Fact_Campaign_Targeting")
targeted_households = set(targeting["household_key"])
redeemers = set(coupons["household_key"])
redemption_rate = 100 * len(redeemers & targeted_households) / len(targeted_households)

page_name = page.split("  ", 1)[1]
st.markdown(f"""
<div class="banner">
  <h1>{page_name}</h1>
  <p>Dunnhumby retail analytics | May 2024 - Nov 2025</p>
</div>
""", unsafe_allow_html=True)

# ---------- page 1: overview ----------
if page_name == "Overview":
    row1 = st.columns(4)
    row1[0].markdown(kpi_card("Total Sales", short(sales), monthly["sales"].tolist()), unsafe_allow_html=True)
    row1[1].markdown(kpi_card("Average Basket Value", f"{sales / baskets:,.2f}",
                              (monthly["sales"] / monthly["baskets"]).tolist()), unsafe_allow_html=True)
    row1[2].markdown(kpi_card("Purchase Frequency", f"{baskets / households:,.2f}",
                              (monthly["baskets"] / monthly["households"]).tolist()), unsafe_allow_html=True)
    row1[3].markdown(kpi_card("Coupon Redemption Rate", f"{redemption_rate:.2f}%"), unsafe_allow_html=True)

    row2 = st.columns(4)
    row2[0].markdown(kpi_card("Baskets", short(baskets), monthly["baskets"].tolist()), unsafe_allow_html=True)
    row2[1].markdown(kpi_card("Active Households", f"{households:,.0f}", monthly["households"].tolist()),
                     unsafe_allow_html=True)
    row2[2].markdown(kpi_card("Total Discount", short(discounts), monthly["discounts"].tolist()),
                     unsafe_allow_html=True)
    row2[3].markdown(kpi_card("Discount Rate", f"{100 * discounts / sales:.2f}%",
                              (monthly["discounts"] / monthly["sales"]).tolist()), unsafe_allow_html=True)

    left, right = st.columns([3, 2])
    with left:
        line_data = monthly.copy()
        line_data["year"] = line_data["year"].astype(str)
        fig = px.line(line_data, x="month_name", y="sales", color="year", markers=True,
                      color_discrete_map={"2024": CHARCOAL, "2025": RED},
                      title="Monthly Sales (May 2024 - Nov 2025)")
        fig.update_xaxes(categoryorder="array", categoryarray=[
            "January", "February", "March", "April", "May", "June", "July",
            "August", "September", "October", "November", "December"], title="")
        fig.update_yaxes(title="Sales")
        st.plotly_chart(style(fig), theme=None)
    with right:
        dept = run_query(
            "SELECT p.department, SUM(f.sales_value) AS sales "
            + sales_from + " WHERE " + conditions
            + " GROUP BY p.department ORDER BY sales DESC LIMIT 10",
            params,
        )
        fig = px.bar(dept, x="sales", y="department", orientation="h",
                     color_discrete_sequence=[RED], title="Top 10 Departments")
        fig.update_yaxes(autorange="reversed", title="")
        fig.update_xaxes(title="Sales")
        st.plotly_chart(style(fig), theme=None)

# ---------- page 2: customer segments ----------
elif page_name == "Customers":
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
        fig.update_layout(legend=dict(orientation="h", y=-0.05))
        st.plotly_chart(style(fig), theme=None)
    with col_b:
        fig = px.bar(seg_sales, x="sales", y="segment", orientation="h",
                     color="segment", color_discrete_map=segment_colors,
                     title="Sales by Segment")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(title="")
        st.plotly_chart(style(fig), theme=None)
    with col_c:
        fig = px.bar(seg_coupons, x="coupons", y="segment", orientation="h",
                     color="segment", color_discrete_map=segment_colors,
                     title="Coupons Redeemed by Segment")
        fig.update_layout(showlegend=False)
        fig.update_yaxes(title="")
        st.plotly_chart(style(fig), theme=None)

    seg_sales["sales_per_household"] = (seg_sales["sales"] / seg_sales["households"]).round(2)
    st.dataframe(seg_sales.sort_values("sales", ascending=False))

# ---------- page 3: campaigns ----------
elif page_name == "Campaigns":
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
    st.plotly_chart(style(fig), theme=None)
    st.dataframe(camp.sort_values("redemption_rate", ascending=False))

# ---------- page 4: association rules ----------
else:
    st.caption("Rules come from 06_mining/technique_2 (association rules, pair-wise).")
    rules = pd.read_csv(rules_path)
    min_lift = st.slider("Minimum lift", 1.0, float(rules["lift"].max()), 2.0)
    shown = rules[rules["lift"] >= min_lift].sort_values("lift", ascending=False).copy()
    shown["support %"] = (shown["support"] * 100).round(2)
    shown["confidence %"] = (shown["confidence"] * 100).round(2)
    shown["lift"] = shown["lift"].round(2)
    st.dataframe(shown[["if_buy", "then_buy", "support %", "confidence %", "lift"]], hide_index=True)
    st.caption("Association is not causation: these rules show products bought together, not why.")

"""
Egypt Retail - Executive BI Dashboard
BIDM Section 5 - Assignment 3 (OLAP, Interactive BI Dashboards, Git & Cloud Deploy)

Student : Mark Mina Sidhom Farid
Seat no.: 29671

Run locally:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# --------------------------------------------------------------------------- #
# Constants
# --------------------------------------------------------------------------- #
STUDENT_NAME = "Mark Mina Sidhom Farid"
SEAT_NO = "29671"
DATA_PATH = Path(__file__).parent / "data" / "egypt_retail_sales.csv"  # relative = cloud-safe
CSAT_TARGET = 4.0

COLORWAY = ["#2DD4BF", "#F2A93B", "#60A5FA", "#F472B6", "#A78BFA", "#94A3B8"]
C_REV, C_MARGIN, C_ALERT = "#60A5FA", "#2DD4BF", "#F87171"

st.set_page_config(
    page_title="Egypt Retail BI | Mark Farid",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 2.2rem; padding-bottom: 2rem;}
      div[data-testid="stMetric"] {
          background: rgba(255,255,255,0.035);
          border: 1px solid rgba(255,255,255,0.08);
          border-radius: 10px; padding: 14px 16px;
      }
      div[data-testid="stMetricValue"] {font-size: 1.7rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- #
# Data layer  (cached -> filter clicks never re-read the CSV)
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner="Loading retail data...")
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order_Date"])
    df["YearMonth"] = df["Order_Date"].dt.to_period("M").astype(str)
    df["Margin_Pct"] = (df["Profit_EGP"] / df["Revenue_EGP"] * 100).clip(-20, 80)
    df["Rating_x_Orders"] = df["Avg_Rating"] * df["Orders"]  # for order-weighted CSAT
    return df


def aggregate(df: pd.DataFrame, by) -> pd.DataFrame:
    """OLAP-style roll-up: group by any dimensions and derive the KPI columns."""
    out = (
        df.groupby(by, as_index=False, observed=True)
        .agg(
            Revenue=("Revenue_EGP", "sum"),
            Profit=("Profit_EGP", "sum"),
            Marketing=("Marketing_Spend_EGP", "sum"),
            Orders=("Orders", "sum"),
            RatingSum=("Rating_x_Orders", "sum"),
        )
    )
    out["Margin"] = out["Profit"] / out["Revenue"] * 100
    out["ROAS"] = out["Revenue"] / out["Marketing"].where(out["Marketing"] > 0)
    out["CSAT"] = out["RatingSum"] / out["Orders"]
    return out


def kpis(df: pd.DataFrame) -> dict:
    """Headline KPIs for any slice of the data (None when slice is empty)."""
    if df.empty:
        return {}
    rev, prof = df["Revenue_EGP"].sum(), df["Profit_EGP"].sum()
    mkt, orders = df["Marketing_Spend_EGP"].sum(), df["Orders"].sum()
    return {
        "revenue": rev,
        "profit": prof,
        "margin": prof / rev * 100,
        "orders": orders,
        "roas": rev / mkt if mkt else float("nan"),
        "csat": df["Rating_x_Orders"].sum() / orders,
    }


def egp(x: float) -> str:
    """Compact currency label: EGP 48.69M / EGP 912K."""
    if abs(x) >= 1e6:
        return f"EGP {x / 1e6:,.2f}M"
    if abs(x) >= 1e3:
        return f"EGP {x / 1e3:,.0f}K"
    return f"EGP {x:,.0f}"


def pct_change(cur: float, prev: float):
    return None if not prev else (cur / prev - 1) * 100


def style(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=COLORWAY,
        margin=dict(l=10, r=10, t=50, b=10),
        font=dict(size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    return fig


df_all = load_data()
D_MIN, D_MAX = df_all["Order_Date"].min().date(), df_all["Order_Date"].max().date()

# --------------------------------------------------------------------------- #
# Sidebar - 4 live filters + comparison + target
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.header("Filters")
    st.caption("Every control below slices and dices the cube live.")

    date_range = st.date_input(
        "Order date range",
        value=(pd.Timestamp("2026-01-01").date(), D_MAX),
        min_value=D_MIN,
        max_value=D_MAX,
        help="Default is H1 2026, so the KPI deltas show year-over-year growth vs H1 2025.",
    )
    branches = st.multiselect(
        "Branch", sorted(df_all["Branch"].unique()), default=sorted(df_all["Branch"].unique())
    )
    categories = st.multiselect(
        "Category", sorted(df_all["Category"].unique()), default=sorted(df_all["Category"].unique())
    )
    channels = st.multiselect(
        "Sales channel", sorted(df_all["Channel"].unique()), default=sorted(df_all["Channel"].unique())
    )

    st.divider()
    compare_mode = st.radio("Compare KPIs against", ["Same period last year", "Previous period"])
    margin_target = st.slider("Profit-margin target (%)", 15.0, 35.0, 24.0, 0.5)

    st.divider()
    st.caption(f"Built by **{STUDENT_NAME}**  \nSeat no. **{SEAT_NO}**  \nBIDM - Section 5, Assignment 3")

# A date_input returns one date while the user is still picking the 2nd one
if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.info("Pick an end date to complete the date range.")
    st.stop()

start, end = (pd.Timestamp(d) for d in date_range)

# --------------------------------------------------------------------------- #
# Filtering + empty-state guard
# --------------------------------------------------------------------------- #
dims = (
    df_all["Branch"].isin(branches)
    & df_all["Category"].isin(categories)
    & df_all["Channel"].isin(channels)
)
filtered = df_all[dims & df_all["Order_Date"].between(start, end)]

st.title("Egypt Retail - Executive BI Dashboard")
st.caption(
    f"{start:%d %b %Y} to {end:%d %b %Y}  |  {len(branches)} branches  |  "
    f"{len(categories)} categories  |  {len(channels)} channels"
)

if filtered.empty:
    st.warning(
        "No sales match the current filters. Select at least one branch, category and "
        "channel, or widen the date range in the sidebar."
    )
    st.stop()

# comparison window
if compare_mode == "Same period last year":
    p_start, p_end = start - pd.DateOffset(years=1), end - pd.DateOffset(years=1)
    cmp_label = "YoY"
else:
    span = (end - start).days + 1
    p_start, p_end = start - pd.Timedelta(days=span), start - pd.Timedelta(days=1)
    cmp_label = "vs prev. period"
prior = df_all[dims & df_all["Order_Date"].between(p_start, p_end)]

cur, prev = kpis(filtered), kpis(prior)
has_prev = bool(prev)

# --------------------------------------------------------------------------- #
# KPI cards (5) - every one has a delta or a target
# --------------------------------------------------------------------------- #
k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "Total revenue",
    egp(cur["revenue"]),
    f"{pct_change(cur['revenue'], prev['revenue']):+.1f}% {cmp_label}" if has_prev else None,
)
k2.metric(
    "Net profit",
    egp(cur["profit"]),
    f"{pct_change(cur['profit'], prev['profit']):+.1f}% {cmp_label}" if has_prev else None,
)
k3.metric(
    "Profit margin",
    f"{cur['margin']:.1f}%",
    f"{cur['margin'] - margin_target:+.1f} pts vs {margin_target:.1f}% target",
    help="Net profit / revenue. Target is set in the sidebar."
    + (f" Previous window margin: {prev['margin']:.1f}%." if has_prev else ""),
)
k4.metric(
    "Marketing ROAS",
    f"{cur['roas']:.1f}x",
    f"{cur['roas'] - prev['roas']:+.1f}x {cmp_label}" if has_prev else None,
    help="Revenue earned per EGP 1 of marketing spend.",
)
k5.metric(
    "Customer rating",
    f"{cur['csat']:.2f} / 5",
    f"{cur['csat'] - CSAT_TARGET:+.2f} vs {CSAT_TARGET:.1f} target",
    help="Order-weighted average rating.",
)

if has_prev:
    st.caption(f"Comparison window: {p_start:%d %b %Y} to {p_end:%d %b %Y} ({compare_mode.lower()}).")
else:
    st.caption("No data exists for the comparison window, so deltas are hidden.")

# --------------------------------------------------------------------------- #
# Automated insight engine  (Section 3 if / elif / else -> live BI alerts)
# --------------------------------------------------------------------------- #
st.subheader("Automated insights")

by_branch = aggregate(filtered, "Branch")
by_cat = aggregate(filtered, "Category")
by_bc = aggregate(filtered, ["Branch", "Category"])

# 1. margin vs target
if cur["margin"] >= margin_target:
    st.success(
        f"Margin is {cur['margin']:.1f}%, {cur['margin'] - margin_target:.1f} pts above the "
        f"{margin_target:.1f}% target."
    )
else:
    st.error(
        f"Margin is {cur['margin']:.1f}%, {margin_target - cur['margin']:.1f} pts BELOW the "
        f"{margin_target:.1f}% target. Review pricing and discounts."
    )

# 2. customer-satisfaction alert (worst Branch x Category slice under the threshold)
weak = by_bc[(by_bc["CSAT"] < CSAT_TARGET) & (by_bc["Orders"] >= 50)].sort_values("CSAT")
if not weak.empty:
    w = weak.iloc[0]
    st.warning(
        f"Action needed: {w['Branch']} - {w['Category']} rating is {w['CSAT']:.2f} / 5.0 "
        f"with a {w['Margin']:.1f}% margin. Investigate fulfilment and warranty quality."
        + (f" ({len(weak) - 1} more slice(s) are below {CSAT_TARGET:.1f}.)" if len(weak) > 1 else "")
    )
else:
    st.success(f"All selected branch-category slices meet the {CSAT_TARGET:.1f} customer rating target.")

# 3. top performer + best / weakest margin category
top_b = by_branch.sort_values("Revenue", ascending=False).iloc[0]
share = top_b["Revenue"] / by_branch["Revenue"].sum() * 100
msg = f"Top performer: {top_b['Branch']} leads with {egp(top_b['Revenue'])} ({share:.1f}% of revenue) and {top_b['ROAS']:.1f}x ROAS."
if len(by_cat) > 1:
    best, worst = by_cat.sort_values("Margin").iloc[-1], by_cat.sort_values("Margin").iloc[0]
    msg += f" Best margin: {best['Category']} ({best['Margin']:.1f}%); weakest: {worst['Category']} ({worst['Margin']:.1f}%)."
st.info(msg)

# 4. month-over-month momentum
monthly = aggregate(filtered, "YearMonth").sort_values("YearMonth")
if len(monthly) >= 2:
    last, before = monthly.iloc[-1], monthly.iloc[-2]
    mom = pct_change(last["Revenue"], before["Revenue"])
    st.info(
        f"Momentum: {last['YearMonth']} revenue is {egp(last['Revenue'])}, "
        f"{mom:+.1f}% vs {before['YearMonth']} (margin {last['Margin']:.1f}%)."
    )

# --------------------------------------------------------------------------- #
# Tabs
# --------------------------------------------------------------------------- #
tab1, tab2, tab3, tab4 = st.tabs(
    ["Executive overview", "OLAP drill-down", "Marketing ROI", "Scorecard & data"]
)

# ---- Tab 1: trend + comparison + part-to-whole ----------------------------- #
with tab1:
    # dual-axis trend: revenue bars + margin line + target
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=monthly["YearMonth"], y=monthly["Revenue"], name="Revenue (EGP)", marker_color=C_REV),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=monthly["YearMonth"], y=monthly["Margin"], name="Margin %", mode="lines+markers",
            line=dict(color=C_MARGIN, width=3),
        ),
        secondary_y=True,
    )
    fig.add_hline(
        y=margin_target, line_dash="dot", line_color="#F2A93B", secondary_y=True,
        annotation_text=f"Target {margin_target:.0f}%", annotation_position="top left",
    )
    fig.update_layout(title="Monthly revenue vs. profit margin", hovermode="x unified")
    fig.update_yaxes(title_text="Revenue (EGP)", secondary_y=False)
    fig.update_yaxes(title_text="Margin %", secondary_y=True, showgrid=False)
    st.plotly_chart(style(fig, 400), width="stretch")

    c1, c2 = st.columns([3, 2])
    with c1:
        cat_sorted = by_cat.sort_values("Revenue")
        fig = px.bar(
            cat_sorted, x="Revenue", y="Category", orientation="h", color="Margin",
            color_continuous_scale="Tealgrn", text_auto=".3s",
            labels={"Revenue": "Revenue (EGP)", "Margin": "Margin %"},
            title="Categories ranked by revenue (colour = margin %)",
        )
        fig.update_traces(hovertemplate="%{y}<br>Revenue: EGP %{x:,.0f}<br>Margin: %{marker.color:.1f}%<extra></extra>")
        st.plotly_chart(style(fig), width="stretch")
    with c2:
        by_ch = aggregate(filtered, "Channel")
        fig = px.pie(by_ch, names="Channel", values="Revenue", hole=0.55, title="Revenue mix by channel")
        fig.update_traces(textinfo="percent+label", hovertemplate="%{label}<br>EGP %{value:,.0f}<extra></extra>")
        fig.update_layout(showlegend=False)
        st.plotly_chart(style(fig), width="stretch")

# ---- Tab 2: OLAP operations -------------------------------------------------- #
with tab2:
    st.caption(
        "Click a slice of the sunburst to drill down Branch > Category > Channel. "
        "Use the pivot below to rotate the cube."
    )
    leaf = aggregate(filtered, ["Branch", "Category", "Channel"])
    fig = px.sunburst(
        leaf, path=["Branch", "Category", "Channel"], values="Revenue", color="Margin",
        color_continuous_scale="RdYlGn", color_continuous_midpoint=margin_target,
        title="Revenue drill-down (colour = margin %, green is above target)",
    )
    fig.update_traces(hovertemplate="%{label}<br>EGP %{value:,.0f}<br>Margin %{color:.1f}%<extra></extra>")
    st.plotly_chart(style(fig, 520), width="stretch")

    st.markdown("**Pivot the cube** - Branch x Category")
    metric = st.radio(
        "Cell value", ["Revenue (EGP M)", "Profit margin %", "Customer rating"], horizontal=True
    )
    col, scale, fmt, mid = {
        "Revenue (EGP M)": ("Revenue", "Tealgrn", ".2f", None),
        "Profit margin %": ("Margin", "RdYlGn", ".1f", margin_target),
        "Customer rating": ("CSAT", "RdYlGn", ".2f", CSAT_TARGET),
    }[metric]
    cube = by_bc.pivot(index="Branch", columns="Category", values=col)
    if col == "Revenue":
        cube = cube / 1e6
    fig = px.imshow(
        cube, text_auto=fmt, aspect="auto", color_continuous_scale=scale,
        color_continuous_midpoint=mid, title=f"{metric} by Branch x Category",
    )
    st.plotly_chart(style(fig, 380), width="stretch")

    fig = px.box(
        filtered, x="Branch", y="Margin_Pct", color="Branch", points=False,
        labels={"Margin_Pct": "Margin % per daily record"},
        title="Margin spread and outliers by branch",
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(style(fig), width="stretch")

# ---- Tab 3: relationship / ROI ---------------------------------------------- #
with tab3:
    sc = aggregate(filtered, ["Branch", "Category", "YearMonth"])
    sc["Profit_size"] = sc["Profit"].clip(lower=1)
    use_ols = len(sc) >= 3
    try:
        fig = px.scatter(
            sc, x="Marketing", y="Revenue", size="Profit_size", color="Category",
            hover_name="Branch", hover_data={"YearMonth": True, "Profit_size": False, "Profit": ":,.0f"},
            trendline="ols" if use_ols else None, trendline_scope="overall",
            trendline_color_override="#F2A93B",
            labels={"Marketing": "Marketing spend (EGP)", "Revenue": "Revenue (EGP)"},
            title="Marketing spend vs. revenue (bubble size = profit)",
        )
        if use_ols:
            r2 = px.get_trendline_results(fig).px_fit_results.iloc[0].rsquared
            st.caption(f"OLS trendline R-squared = {r2:.2f}: marketing spend moves closely with revenue. Budgets scale with sales, so this is association, not proof of causation.")
    except ImportError:  # statsmodels missing -> still show the chart
        fig = px.scatter(sc, x="Marketing", y="Revenue", size="Profit_size", color="Category", hover_name="Branch")
    st.plotly_chart(style(fig, 460), width="stretch")

    roas = aggregate(filtered, ["Channel", "Category"])
    fig = px.bar(
        roas, x="Category", y="ROAS", color="Channel", barmode="group",
        labels={"ROAS": "ROAS (revenue per EGP 1 of spend)"},
        title="Which category-channel pairs return the most per EGP of marketing?",
    )
    st.plotly_chart(style(fig), width="stretch")

# ---- Tab 4: scorecard + downloads ------------------------------------------- #
with tab4:
    trend = (
        aggregate(filtered, ["Branch", "YearMonth"])
        .sort_values("YearMonth")
        .groupby("Branch")["Revenue"]
        .apply(lambda s: (s.tail(6) / 1e6).round(3).tolist())
        .rename("Monthly_Trend")
        .reset_index()
    )
    scorecard = by_branch.merge(trend, on="Branch").sort_values("Revenue", ascending=False)
    scorecard["Revenue_M"] = scorecard["Revenue"] / 1e6
    scorecard = scorecard[["Branch", "Revenue_M", "Margin", "ROAS", "CSAT", "Orders", "Monthly_Trend"]]

    st.markdown("**Branch scorecard**")
    st.dataframe(
        scorecard,
        width="stretch",
        hide_index=True,
        column_config={
            "Revenue_M": st.column_config.ProgressColumn(
                "Revenue (EGP M)", format="%.2f", min_value=0, max_value=float(scorecard["Revenue_M"].max())
            ),
            "Margin": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
            "ROAS": st.column_config.NumberColumn("ROAS", format="%.1fx"),
            "CSAT": st.column_config.NumberColumn("CSAT", format="%.2f ⭐"),
            "Orders": st.column_config.NumberColumn("Orders", format="%d"),
            "Monthly_Trend": st.column_config.LineChartColumn("6-month trend"),
        },
    )

    d1, d2, _ = st.columns([1, 1, 2])
    d1.download_button(
        "Download filtered data (CSV)",
        data=filtered.drop(columns=["Rating_x_Orders", "YearMonth"]).to_csv(index=False).encode("utf-8"),
        file_name=f"egypt_retail_{start:%Y%m%d}_{end:%Y%m%d}.csv",
        mime="text/csv",
    )
    d2.download_button(
        "Download scorecard (CSV)",
        data=scorecard.drop(columns=["Monthly_Trend"]).to_csv(index=False).encode("utf-8"),
        file_name="branch_scorecard.csv",
        mime="text/csv",
    )

    st.markdown(f"**Underlying records** - {len(filtered):,} rows (showing the latest 500)")
    st.dataframe(
        filtered.drop(columns=["Rating_x_Orders", "YearMonth", "Margin_Pct"])
        .sort_values("Order_Date", ascending=False)
        .head(500),
        width="stretch",
        hide_index=True,
    )

st.divider()
st.caption(
    f"BIDM Section 5 - Assignment 3  |  {STUDENT_NAME}  |  Seat no. {SEAT_NO}  |  "
    "Dataset: simulated Egypt retail sales (see README)"
)

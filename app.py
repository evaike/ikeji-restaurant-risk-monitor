import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Restaurant Risk & Profit Monitor", layout="wide")

st.title("Restaurant Profit Leakage & Risk Monitor")
st.caption("Demo uses simulated multi-branch restaurant data for illustration.")

# Executive Summary
st.markdown("""
### Executive Summary
This dashboard highlights unusual cost spikes, inventory discrepancies, and transaction irregularities that may indicate operational leakage across branches.
""")

df = pd.read_csv("data/restaurant_data.csv")
df["date"] = pd.to_datetime(df["date"])

# Sidebar filters
st.sidebar.header("Filters")
branches = sorted(df["branch"].unique())
shifts = sorted(df["shift"].unique())

selected_branches = st.sidebar.multiselect("Branch", branches, default=branches)
selected_shifts = st.sidebar.multiselect("Shift", shifts, default=shifts)

min_d, max_d = df["date"].min().date(), df["date"].max().date()
date_range = st.sidebar.date_input("Date range", value=(min_d, max_d))

# Defensive date handling to prevent crashes
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, tuple) and len(date_range) == 1:
    start_date = end_date = date_range[0]
else:
    # Single date selected
    start_date = end_date = date_range

filtered = df[
    (df["branch"].isin(selected_branches)) &
    (df["shift"].isin(selected_shifts)) &
    (df["date"] >= pd.to_datetime(start_date)) &
    (df["date"] <= pd.to_datetime(end_date))
].copy()

# --- Risk Scoring System ---
# Thresholds (business-friendly)
food_cost_threshold = filtered["food_cost_pct"].mean() + 2 * filtered["food_cost_pct"].std()
void_threshold = filtered["voids"].mean() + 2 * filtered["voids"].std()
inv_threshold = 0.08  # 8% variance threshold

# Risk flags
filtered["flag_food_cost"] = (filtered["food_cost_pct"] > food_cost_threshold).astype(int)
filtered["flag_inventory"] = (filtered["inventory_variance_pct"] > inv_threshold).astype(int)
filtered["flag_voids"] = (filtered["voids"] > void_threshold).astype(int)

# Risk score
filtered["risk_score"] = filtered["flag_food_cost"] + filtered["flag_inventory"] + filtered["flag_voids"]

def severity(score: int) -> str:
    if score >= 3:
        return "High"
    elif score == 2:
        return "Medium"
    elif score == 1:
        return "Low"
    return "None"

filtered["severity"] = filtered["risk_score"].apply(severity)

# --- Aggregation to reduce chart noise (daily by branch) ---
daily = (
    filtered.groupby(["date", "branch"], as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        food_cost_pct=("food_cost_pct", "mean"),
        inventory_variance_pct=("inventory_variance_pct", "mean"),
        voids=("voids", "sum"),
        refunds=("refunds", "sum"),
        gross_profit=("gross_profit", "sum"),
    )
)

# KPIs
risk_events_total = int((filtered["risk_score"] > 0).sum())
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Revenue", f"£{filtered['revenue'].sum():,.0f}")
c2.metric("Gross Profit", f"£{filtered['gross_profit'].sum():,.0f}")
c3.metric("Avg Food Cost %", f"{filtered['food_cost_pct'].mean()*100:.1f}%")
c4.metric("Inventory Variance", f"£{filtered['inventory_variance'].sum():,.0f}")
c5.metric("Voids / Refunds", f"{int(filtered['voids'].sum())} / {int(filtered['refunds'].sum())}")
c6.metric("Risk Events", risk_events_total, delta=None, delta_color="inverse")

st.divider()

# Charts (using daily aggregated data)
left, right = st.columns(2)

with left:
    fig_rev = px.line(daily, x="date", y="revenue", color="branch",
                      title="Revenue Trend by Branch (Daily)",
                      labels={"revenue": "Revenue (£)", "date": "Date"})
    fig_rev.update_layout(hovermode="x unified")
    st.plotly_chart(fig_rev, use_container_width=True)

with right:
    # Convert to percentage for display
    daily_fc = daily.copy()
    daily_fc["food_cost_pct_display"] = daily_fc["food_cost_pct"] * 100
    fig_fc = px.line(daily_fc, x="date", y="food_cost_pct_display", color="branch",
                     title="Food Cost % Trend by Branch (Daily)",
                     labels={"food_cost_pct_display": "Food Cost %", "date": "Date"})
    fig_fc.update_layout(hovermode="x unified")
    st.plotly_chart(fig_fc, use_container_width=True)

# Inventory variance chart
daily_inv = daily.copy()
daily_inv["inventory_variance_pct_display"] = daily_inv["inventory_variance_pct"] * 100
fig_inv = px.line(daily_inv, x="date", y="inventory_variance_pct_display", color="branch",
                  title="Inventory Variance % - Higher = Possible Leakage (Daily)",
                  labels={"inventory_variance_pct_display": "Variance %", "date": "Date"})
fig_inv.update_layout(hovermode="x unified")
st.plotly_chart(fig_inv, use_container_width=True)

st.divider()

# Risk alerts
st.subheader("Operational Risk Alerts")

alerts = filtered[filtered["risk_score"] > 0].copy()

def build_reason(r):
    reasons = []
    if r["flag_food_cost"] == 1:
        reasons.append("Food cost spike")
    if r["flag_inventory"] == 1:
        reasons.append("High inventory variance")
    if r["flag_voids"] == 1:
        reasons.append("Unusual void activity")
    return ", ".join(reasons)

if len(alerts) > 0:
    st.error(f"⚠️ {len(alerts)} high-risk operational events detected in the selected period.")

    alerts["alert_reason"] = alerts.apply(build_reason, axis=1)
    alerts["date_display"] = pd.to_datetime(alerts["date"]).dt.date

    # Format for non-tech users
    alerts["Revenue (£)"] = alerts["revenue"].apply(lambda x: f"£{x:,.2f}")
    alerts["Food Cost %"] = (alerts["food_cost_pct"] * 100).apply(lambda x: f"{x:.1f}%")
    alerts["Inventory Variance %"] = (alerts["inventory_variance_pct"] * 100).apply(lambda x: f"{x:.1f}%")

    # Sort severity: High -> Medium -> Low
    severity_order = {"High": 0, "Medium": 1, "Low": 2}
    alerts["severity_sort"] = alerts["severity"].map(severity_order)

    # Sort first, then select columns
    alerts = alerts.sort_values(["severity_sort", "date_display"], ascending=[True, False])

    show_cols = [
        "date_display", "severity", "branch", "shift", "staff_id",
        "Revenue (£)", "Food Cost %", "Inventory Variance %",
        "voids", "refunds", "alert_reason"
    ]

    alerts_display = alerts[show_cols].copy()
    alerts_display.columns = ["Date", "Severity", "Branch", "Shift", "Staff ID",
                               "Revenue", "Food Cost %", "Inventory Var %",
                               "Voids", "Refunds", "Issue"]

    st.dataframe(alerts_display, use_container_width=True)
else:
    st.success("✅ No risk alerts detected for the selected filters.")

st.divider()

# Branch Performance Summary
st.subheader("Branch Performance Summary")

branch_summary = (
    filtered.groupby("branch", as_index=False)
    .agg(
        revenue=("revenue", "sum"),
        gross_profit=("gross_profit", "sum"),
        avg_food_cost_pct=("food_cost_pct", "mean"),
        inventory_variance_total=("inventory_variance", "sum"),
        voids=("voids", "sum"),
        refunds=("refunds", "sum"),
        risk_events=("risk_score", lambda x: int((x > 0).sum()))
    )
)

# Format for display
branch_summary["Revenue"] = branch_summary["revenue"].apply(lambda x: f"£{x:,.0f}")
branch_summary["Gross Profit"] = branch_summary["gross_profit"].apply(lambda x: f"£{x:,.0f}")
branch_summary["Avg Food Cost %"] = (branch_summary["avg_food_cost_pct"] * 100).apply(lambda x: f"{x:.1f}%")
branch_summary["Inventory Variance"] = branch_summary["inventory_variance_total"].apply(lambda x: f"£{x:,.0f}")

branch_display = branch_summary[["branch", "Revenue", "Gross Profit", "Avg Food Cost %",
                                  "Inventory Variance", "voids", "refunds", "risk_events"]]
branch_display.columns = ["Branch", "Total Revenue", "Gross Profit", "Avg Food Cost %",
                          "Inventory Variance (£)", "Total Voids", "Total Refunds", "Risk Events"]

st.dataframe(branch_display, use_container_width=True)

st.divider()

# Staff risk leaderboard
st.subheader("Staff Risk Leaderboard (Voids + Refunds)")

staff = (
    filtered.groupby(["staff_id", "branch"], as_index=False)
    .agg(
        voids=("voids", "sum"),
        refunds=("refunds", "sum"),
        revenue=("revenue", "sum"),
        risk_score=("risk_score", "sum")
    )
)

staff["risk_events"] = staff["voids"] + staff["refunds"]
staff["Revenue"] = staff["revenue"].apply(lambda x: f"£{x:,.0f}")
staff = staff.sort_values(["risk_events", "risk_score"], ascending=False).head(15)

staff_display = staff[["staff_id", "branch", "Revenue", "voids", "refunds", "risk_events", "risk_score"]]
staff_display.columns = ["Staff ID", "Branch", "Revenue Handled", "Voids", "Refunds", "Total Risk Events", "Risk Score"]

st.dataframe(staff_display, use_container_width=True)

st.caption("💡 Higher risk scores indicate unusual patterns that warrant investigation.")

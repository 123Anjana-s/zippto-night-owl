from pathlib import Path
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent.parent / "data"

@st.cache_data
def load():
    df = pd.read_csv(DATA / "orders_final.csv", parse_dates=["ts"])
    exp = pd.read_csv(DATA / "experiment_assignment.csv")
    rider = pd.read_csv(DATA / "cost_rider_by_hour.csv")
    stores = pd.read_csv(DATA / "stores.csv")
    df = df.merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
    df["hour"] = df["ts"].dt.hour
    df = df.merge(rider, on="hour", how="left")
    df["week"] = (df["ts"] - pd.Timestamp("2026-08-03")).dt.days // 7 + 1
    df["margin"] = (0.22 * (df["gmv"] - df["discount"]) + df["delivery_fee"]
                    - df["rider_cost_per_order"] - 7)
    # share each city's weekly night store cost across its night orders
    night = df["since_launch"] & (df["band"] == "night")
    weekly_cost = stores[stores["night_enabled"]].groupby("city").size() * 7 * 2300
    n = df[night].groupby(["city", "week"])["order_id"].transform("count")
    df.loc[night, "margin"] -= df.loc[night, "city"].map(weekly_cost) / n
    df["on_time"] = df["delivered_minutes"] <= df["promised_minutes"]
    return df

df = load()
st.title("Zippto Night Owl Dashboard")

city = st.sidebar.multiselect("City", sorted(df["city"].unique()))
band = st.sidebar.multiselect("Hour band", ["day", "night"])
group = st.sidebar.multiselect("Experiment group", ["control", "free_delivery"])
weeks = st.sidebar.slider("Week (launch = week 9)", 1, 16, (9, 16))

d = df[df["week"].between(*weeks)]
for col, chosen in [("city", city), ("band", band), ("experiment_group", group)]:
    if chosen:
        d = d[d[col].isin(chosen)]
if d.empty:
    st.warning("No orders for these filters.")
    st.stop()

per_customer = d["customer_id"].value_counts()
c = st.columns(3)
c[0].metric("Orders", f"{len(d):,}")
c[1].metric("GMV", f"₹{d['gmv'].sum():,.0f}")
c[2].metric("AOV", f"₹{d['gmv'].mean():,.2f}")
c = st.columns(3)
c[0].metric("Margin per order", f"₹{d['margin'].mean():,.2f}")
c[1].metric("Repeat rate", f"{(per_customer >= 2).mean():.1%}")
c[2].metric("On-time", f"{d['on_time'].mean():.1%}")

st.subheader("Orders by week")
st.line_chart(d.groupby("week").size())

st.subheader("Drill down")
level = st.selectbox("By", ["city", "store_id", "week", "hour", "band", "experiment_group"])
table = d.groupby(level).agg(orders=("order_id", "count"), gmv=("gmv", "sum"),
                             aov=("gmv", "mean"), margin_per_order=("margin", "mean"),
                             on_time=("on_time", "mean"))
table["on_time"] *= 100
st.dataframe(table.round(2))
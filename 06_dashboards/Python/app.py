# Olist Delivery Dashboard - BIDM Project (Stage 6: Python dashboard)
# To run:  streamlit run app.py

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------
# 1. Page setup
# ---------------------------------------------------------
st.set_page_config(page_title="Olist Delivery Dashboard", layout="wide")
st.title("Olist Delivery Dashboard")
st.write("Why do some orders arrive late in Brazil? (Olist data, Jan 2017 - Aug 2018)")


# ---------------------------------------------------------
# 2. Load the data (files created in Stage 4)
# ---------------------------------------------------------
@st.cache_data
def load_data():
    orders = pd.read_csv("data/orders_features.csv")
    states = pd.read_csv("data/state_summary.csv")
    sellers = pd.read_csv("data/seller_summary.csv")
    return orders, states, sellers


orders, state_summary, seller_summary = load_data()

# make the date a real date and add a month column
orders["purchase_date"] = pd.to_datetime(orders["purchase_date"])
orders["month"] = orders["purchase_date"].dt.strftime("%Y-%m")

# late rate of the whole data (we use it to compare)
overall_late_rate = orders["is_late"].mean() * 100


# ---------------------------------------------------------
# 3. Sidebar filters
# ---------------------------------------------------------
st.sidebar.header("Filters")

# date filter
min_date = orders["purchase_date"].min().date()
max_date = orders["purchase_date"].max().date()
dates = st.sidebar.date_input("Purchase date", (min_date, max_date),
                              min_value=min_date, max_value=max_date)

# region, state and category filters
all_regions = sorted(orders["region"].unique())
selected_regions = st.sidebar.multiselect("Region", all_regions)

all_states = sorted(orders["state"].unique())
selected_states = st.sidebar.multiselect("Customer state", all_states)

all_categories = sorted(orders["category_grouped"].unique())
selected_categories = st.sidebar.multiselect("Product category", all_categories)

# route filter
route = st.sidebar.radio("Route", ["All", "Same state", "Different state"])

st.sidebar.write("Leave a filter empty to show everything.")

# apply the filters
df = orders.copy()

if len(dates) == 2:
    df = df[df["purchase_date"] >= pd.to_datetime(dates[0])]
    df = df[df["purchase_date"] <= pd.to_datetime(dates[1])]

if len(selected_regions) > 0:
    df = df[df["region"].isin(selected_regions)]

if len(selected_states) > 0:
    df = df[df["state"].isin(selected_states)]

if len(selected_categories) > 0:
    df = df[df["category_grouped"].isin(selected_categories)]

if route == "Same state":
    df = df[df["same_state"] == 1]
elif route == "Different state":
    df = df[df["same_state"] == 0]

# stop if the filters give no data
if len(df) == 0:
    st.warning("No orders match these filters. Please change the filters.")
    st.stop()


# ---------------------------------------------------------
# 4. KPIs
# ---------------------------------------------------------
total_orders = len(df)
total_revenue = df["revenue"].sum()
avg_order_value = df["revenue"].mean()
late_orders = df["is_late"].sum()
late_rate = df["is_late"].mean() * 100
avg_freight = df["freight"].mean()

col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("Total orders", f"{total_orders:,}")
col2.metric("Revenue (R$)", f"{total_revenue / 1000000:.2f}M")
col3.metric("Avg order value (R$)", f"{avg_order_value:.0f}")
col4.metric("Late orders", f"{late_orders:,}")
col5.metric("Late rate", f"{late_rate:.1f}%",
            f"{late_rate - overall_late_rate:.1f} vs overall", delta_color="inverse")
col6.metric("Avg freight (R$)", f"{avg_freight:.1f}")

st.divider()


# ---------------------------------------------------------
# 5. Tabs
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Overview", "Where", "When", "Why", "Categories", "Sellers"])


# ----- Tab 1: Overview -----
with tab1:
    st.subheader("Orders and late rate over time")

    monthly = df.groupby("month").agg(
        orders=("order_id", "count"),
        revenue=("revenue", "sum"),
        late_rate=("is_late", "mean")).reset_index()
    monthly["late_rate"] = monthly["late_rate"] * 100

    left, right = st.columns(2)

    fig = px.bar(monthly, x="month", y="revenue", title="Monthly revenue (R$)")
    left.plotly_chart(fig, width="stretch")

    fig = px.line(monthly, x="month", y="late_rate", markers=True,
                  title="Monthly late rate (%)")
    right.plotly_chart(fig, width="stretch")

    st.subheader("Late rate by region")
    by_region = df.groupby("region")["is_late"].mean().reset_index()
    by_region["is_late"] = by_region["is_late"] * 100
    fig = px.bar(by_region, x="region", y="is_late",
                 labels={"is_late": "Late rate (%)"})
    st.plotly_chart(fig, width="stretch")

    st.info("Hypothesis 1: North and Northeast have a higher late rate than the other regions.")
    remote = df[df["region"].isin(["North", "Northeast"])]
    other = df[~df["region"].isin(["North", "Northeast"])]
    if len(remote) > 0 and len(other) > 0:
        st.write(f"Remote regions: {remote['is_late'].mean() * 100:.1f}% late")
        st.write(f"Other regions: {other['is_late'].mean() * 100:.1f}% late")
    else:
        st.write("Choose a selection with both remote and other regions to compare.")


# ----- Tab 2: Where -----
with tab2:
    st.subheader("Late rate by customer state")

    min_orders = st.slider("Minimum orders per state", 1, 500, 100)

    by_state = df.groupby("state").agg(
        orders=("order_id", "count"),
        late_orders=("is_late", "sum"),
        late_rate=("is_late", "mean")).reset_index()
    by_state["late_rate"] = by_state["late_rate"] * 100
    by_state = by_state[by_state["orders"] >= min_orders]
    by_state = by_state.sort_values("late_rate", ascending=False)

    fig = px.bar(by_state, x="state", y="late_rate",
                 labels={"late_rate": "Late rate (%)"},
                 title="Late rate by state")
    st.plotly_chart(fig, width="stretch")

    fig = px.scatter(by_state, x="orders", y="late_rate", size="late_orders",
                     hover_name="state", title="Orders vs late rate (bubble = late orders)",
                     labels={"late_rate": "Late rate (%)"})
    st.plotly_chart(fig, width="stretch")

    st.subheader("Review score and delivery days by state")
    st.caption("This chart comes from the Stage 4 state summary. It does not change with the filters.")
    fig = px.scatter(state_summary, x="avg_delivery_days", y="avg_review",
                     size="orders", color="region", hover_name="state")
    st.plotly_chart(fig, width="stretch")


# ----- Tab 3: When -----
with tab3:
    st.subheader("Late rate by weekday and hour")

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heat = df.pivot_table(index="day_name", columns="hour", values="is_late", aggfunc="mean")
    heat = heat.reindex(days) * 100

    fig = px.imshow(heat, aspect="auto", color_continuous_scale="Reds",
                    labels={"x": "Hour", "y": "Day", "color": "Late rate (%)"})
    st.plotly_chart(fig, width="stretch")

    by_day = df.groupby("day_name")["is_late"].mean().reindex(days).reset_index()
    by_day["is_late"] = by_day["is_late"] * 100
    fig = px.bar(by_day, x="day_name", y="is_late",
                 labels={"is_late": "Late rate (%)", "day_name": "Day"},
                 title="Late rate by weekday")
    st.plotly_chart(fig, width="stretch")


# ----- Tab 4: Why -----
with tab4:
    st.subheader("What makes an order late?")

    # distance groups
    df["distance_group"] = pd.cut(df["distance_km"], [-1, 100, 300, 600, 1000, 2000, 5000],
                                  labels=["0-100", "100-300", "300-600", "600-1000", "1000-2000", "2000+"])
    by_distance = df.groupby("distance_group", observed=True)["is_late"].mean().reset_index()
    by_distance["is_late"] = by_distance["is_late"] * 100

    # weight groups
    df["weight_group"] = pd.cut(df["weight_g"], [-1, 500, 1000, 2000, 5000, 10000, 1000000],
                                labels=["<0.5kg", "0.5-1kg", "1-2kg", "2-5kg", "5-10kg", "10kg+"])
    by_weight = df.groupby("weight_group", observed=True)["is_late"].mean().reset_index()
    by_weight["is_late"] = by_weight["is_late"] * 100

    # same state or not
    by_route = df.groupby("same_state")["is_late"].mean().reset_index()
    by_route["is_late"] = by_route["is_late"] * 100
    by_route["same_state"] = by_route["same_state"].map({0: "Different state", 1: "Same state"})

    # number of sellers
    df["many_sellers"] = df["n_sellers"].apply(lambda x: "Several sellers" if x > 1 else "One seller")
    by_sellers = df.groupby("many_sellers")["is_late"].mean().reset_index()
    by_sellers["is_late"] = by_sellers["is_late"] * 100

    left, right = st.columns(2)
    fig = px.bar(by_distance, x="distance_group", y="is_late",
                 labels={"is_late": "Late rate (%)", "distance_group": "Distance (km)"},
                 title="Distance")
    left.plotly_chart(fig, width="stretch")

    fig = px.bar(by_weight, x="weight_group", y="is_late",
                 labels={"is_late": "Late rate (%)", "weight_group": "Weight"},
                 title="Product weight")
    right.plotly_chart(fig, width="stretch")

    left, right = st.columns(2)
    fig = px.bar(by_route, x="same_state", y="is_late",
                 labels={"is_late": "Late rate (%)", "same_state": "Route"},
                 title="Same state or different state")
    left.plotly_chart(fig, width="stretch")

    fig = px.bar(by_sellers, x="many_sellers", y="is_late",
                 labels={"is_late": "Late rate (%)", "many_sellers": "Sellers in the order"},
                 title="Number of sellers")
    right.plotly_chart(fig, width="stretch")


# ----- Tab 5: Categories -----
with tab5:
    st.subheader("Product categories")

    by_category = df.groupby("category").agg(
        orders=("order_id", "count"),
        revenue=("revenue", "sum"),
        late_rate=("is_late", "mean")).reset_index()
    by_category["late_rate"] = by_category["late_rate"] * 100

    left, right = st.columns(2)

    top_revenue = by_category.sort_values("revenue", ascending=False).head(10)
    fig = px.bar(top_revenue, x="revenue", y="category", orientation="h",
                 title="Top 10 categories by revenue (R$)")
    fig.update_yaxes(autorange="reversed")
    left.plotly_chart(fig, width="stretch")

    min_cat_orders = st.slider("Minimum orders per category", 10, 1000, 200)
    big_categories = by_category[by_category["orders"] >= min_cat_orders]
    top_late = big_categories.sort_values("late_rate", ascending=False).head(10)
    fig = px.bar(top_late, x="late_rate", y="category", orientation="h",
                 labels={"late_rate": "Late rate (%)"},
                 title="10 categories with the highest late rate")
    fig.update_yaxes(autorange="reversed")
    right.plotly_chart(fig, width="stretch")


# ----- Tab 6: Sellers -----
with tab6:
    st.subheader("Sellers")
    st.caption("This tab uses the Stage 4 seller summary. It does not change with the sidebar filters.")

    min_seller_orders = st.slider("Minimum orders per seller", 1, 300, 30)
    sellers = seller_summary[seller_summary["orders"] >= min_seller_orders].copy()
    sellers["late_rate"] = sellers["late_rate"] * 100

    if len(sellers) == 0:
        st.warning("No sellers match. Lower the minimum orders.")
    else:
        fig = px.scatter(sellers, x="avg_handover_days", y="late_rate", size="orders",
                         color="avg_review", hover_name="state",
                         labels={"avg_handover_days": "Average days to hand over the package",
                                 "late_rate": "Late rate (%)"},
                         title="Do slow sellers cause late deliveries?")
        st.plotly_chart(fig, width="stretch")

        st.write("Top 10 sellers by number of late orders:")
        worst = sellers.sort_values("late_orders", ascending=False).head(10)
        st.dataframe(worst, hide_index=True)

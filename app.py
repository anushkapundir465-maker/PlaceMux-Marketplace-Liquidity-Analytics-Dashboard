import random
import uuid
from datetime import datetime, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Constants for the fake marketplace generator
CATEGORY_LIST = [
    "Home Services",
    "Digital Services",
    "Experiences",
    "Goods",
    "Consulting",
]
EVENT_TYPES = [
    "listing_created",
    "listing_viewed",
    "search_performed",
    "booking_initiated",
    "booking_completed",
    "booking_cancelled",
    "repeat_booking_made",
]


def setup_page() -> None:
    """Configure Streamlit page metadata and display the dashboard title."""
    st.set_page_config(
        page_title="PlaceMux Marketplace Liquidity Analytics Dashboard",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.title("PlaceMux Marketplace Liquidity Analytics Dashboard")
    st.markdown(
        "PlaceMux Marketplace Health Monitor delivers liquidity, conversion, and seller activation analytics for a fictional marketplace."
    )


def random_date(start: datetime, end: datetime) -> datetime:
    """Return a random datetime between start and end."""
    span = end - start
    return start + timedelta(seconds=random.randint(0, int(span.total_seconds())))


@st.cache_data
def generate_marketplace_data(seed: int = 42):
    """Generate sellers, buyers, listings, bookings, and event logs for the dashboard."""
    random.seed(seed)

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    seller_count = 100
    buyer_count = 300
    listing_count = 500
    booking_count = 1000

    sellers = []
    for idx in range(1, seller_count + 1):
        sellers.append(
            {
                "seller_id": f"S{idx:03d}",
                "seller_name": f"Seller {idx}",
                "seller_since": random_date(today - timedelta(days=365), today).date(),
                "seller_rating": round(random.uniform(3.6, 5.0), 2),
            }
        )
    sellers_df = pd.DataFrame(sellers)

    buyers = []
    for idx in range(1, buyer_count + 1):
        buyers.append(
            {
                "buyer_id": f"B{idx:03d}",
                "buyer_name": f"Buyer {idx}",
                "buyer_join_date": random_date(today - timedelta(days=365), today).date(),
            }
        )
    buyers_df = pd.DataFrame(buyers)

    listings = []
    for idx in range(1, listing_count + 1):
        seller_id = random.choice(sellers_df["seller_id"].tolist())
        category = random.choice(CATEGORY_LIST)
        created_at = random_date(today - timedelta(days=180), today)
        listings.append(
            {
                "listing_id": f"L{idx:04d}",
                "seller_id": seller_id,
                "category": category,
                "title": f"{category} Package {idx}",
                "price": round(random.uniform(20, 500), 2),
                "created_at": created_at,
                "status": random.choice(["active", "paused", "sold"]),
            }
        )
    listings_df = pd.DataFrame(listings)

    bookings = []
    for idx in range(1, booking_count + 1):
        listing = listings_df.sample(1).iloc[0]
        buyer = buyers_df.sample(1).iloc[0]
        created_at = random_date(listing["created_at"], today)
        status = random.choices(["completed", "cancelled"], weights=[0.78, 0.22])[0]
        completed_at = created_at + timedelta(days=random.randint(0, 10)) if status == "completed" else None
        quantity = random.randint(1, 3)
        total_price = round(listing["price"] * quantity * random.uniform(0.9, 1.1), 2)

        bookings.append(
            {
                "booking_id": f"BK{idx:05d}",
                "listing_id": listing["listing_id"],
                "seller_id": listing["seller_id"],
                "buyer_id": buyer["buyer_id"],
                "category": listing["category"],
                "created_at": created_at,
                "status": status,
                "completed_at": completed_at,
                "quantity": quantity,
                "total_price": total_price,
            }
        )
    bookings_df = pd.DataFrame(bookings)
    bookings_df["created_at"] = pd.to_datetime(bookings_df["created_at"])
    bookings_df["completed_at"] = pd.to_datetime(bookings_df["completed_at"])

    event_logs = []
    event_counter = 1

    for _, listing in listings_df.iterrows():
        event_logs.append(
            {
                "event_id": f"EV{event_counter:06d}",
                "event_type": "listing_created",
                "seller_id": listing["seller_id"],
                "buyer_id": None,
                "listing_id": listing["listing_id"],
                "category": listing["category"],
                "event_time": listing["created_at"],
                "search_term": None,
                "booking_id": None,
                "value": listing["price"],
            }
        )
        event_counter += 1

        view_count = random.randint(2, 16)
        for _ in range(view_count):
            event_logs.append(
                {
                    "event_id": f"EV{event_counter:06d}",
                    "event_type": "listing_viewed",
                    "seller_id": listing["seller_id"],
                    "buyer_id": random.choice(buyers_df["buyer_id"].tolist()),
                    "listing_id": listing["listing_id"],
                    "category": listing["category"],
                    "event_time": random_date(listing["created_at"], today),
                    "search_term": None,
                    "booking_id": None,
                    "value": listing["price"],
                }
            )
            event_counter += 1

    search_events = 1200
    for _ in range(search_events):
        buyer = buyers_df.sample(1).iloc[0]
        category = random.choice(CATEGORY_LIST)
        event_logs.append(
            {
                "event_id": f"EV{event_counter:06d}",
                "event_type": "search_performed",
                "seller_id": None,
                "buyer_id": buyer["buyer_id"],
                "listing_id": None,
                "category": category,
                "event_time": random_date(today - timedelta(days=180), today),
                "search_term": f"{category.lower()} services",
                "booking_id": None,
                "value": None,
            }
        )
        event_counter += 1

    for _, booking in bookings_df.iterrows():
        event_logs.append(
            {
                "event_id": f"EV{event_counter:06d}",
                "event_type": "booking_initiated",
                "seller_id": booking["seller_id"],
                "buyer_id": booking["buyer_id"],
                "listing_id": booking["listing_id"],
                "category": booking["category"],
                "event_time": booking["created_at"],
                "search_term": None,
                "booking_id": booking["booking_id"],
                "value": booking["total_price"],
            }
        )
        event_counter += 1

        if booking["status"] == "completed":
            event_logs.append(
                {
                    "event_id": f"EV{event_counter:06d}",
                    "event_type": "booking_completed",
                    "seller_id": booking["seller_id"],
                    "buyer_id": booking["buyer_id"],
                    "listing_id": booking["listing_id"],
                    "category": booking["category"],
                    "event_time": booking["completed_at"],
                    "search_term": None,
                    "booking_id": booking["booking_id"],
                    "value": booking["total_price"],
                }
            )
        else:
            event_logs.append(
                {
                    "event_id": f"EV{event_counter:06d}",
                    "event_type": "booking_cancelled",
                    "seller_id": booking["seller_id"],
                    "buyer_id": booking["buyer_id"],
                    "listing_id": booking["listing_id"],
                    "category": booking["category"],
                    "event_time": booking["created_at"],
                    "search_term": None,
                    "booking_id": booking["booking_id"],
                    "value": booking["total_price"],
                }
            )
        event_counter += 1

    completed_bookings = bookings_df[bookings_df["status"] == "completed"]
    repeat_buyers = (
        completed_bookings["buyer_id"].value_counts().loc[lambda x: x > 1].index.tolist()
    )
    for buyer_id in repeat_buyers:
        buyer_bookings = completed_bookings[completed_bookings["buyer_id"] == buyer_id].sort_values(
            "completed_at"
        )
        if len(buyer_bookings) > 1:
            repeat_booking = buyer_bookings.iloc[1]
            event_logs.append(
                {
                    "event_id": f"EV{event_counter:06d}",
                    "event_type": "repeat_booking_made",
                    "seller_id": repeat_booking["seller_id"],
                    "buyer_id": repeat_booking["buyer_id"],
                    "listing_id": repeat_booking["listing_id"],
                    "category": repeat_booking["category"],
                    "event_time": repeat_booking["completed_at"],
                    "search_term": None,
                    "booking_id": repeat_booking["booking_id"],
                    "value": repeat_booking["total_price"],
                }
            )
            event_counter += 1

    event_logs_df = pd.DataFrame(event_logs)
    event_logs_df["event_time"] = pd.to_datetime(event_logs_df["event_time"])

    return sellers_df, buyers_df, listings_df, bookings_df, event_logs_df


def build_sidebar_filters(listings: pd.DataFrame):
    """Create sidebar filters for date range, listing category, and seller ID."""
    st.sidebar.header("Marketplace Filters")
    min_date = listings["created_at"].min().date()
    max_date = listings["created_at"].max().date()

    date_range = st.sidebar.date_input(
        "Date Range",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date,
    )
    if len(date_range) != 2:
        date_range = [min_date, max_date]

    category_options = ["All"] + sorted(listings["category"].unique().tolist())
    category = st.sidebar.selectbox("Listing Category", category_options, index=0)

    seller_options = ["All"] + sorted(listings["seller_id"].unique().tolist())
    seller_id = st.sidebar.selectbox("Seller ID", seller_options, index=0)

    return date_range, category, seller_id


def filter_data(
    listings: pd.DataFrame,
    bookings: pd.DataFrame,
    event_logs: pd.DataFrame,
    date_range,
    category: str,
    seller_id: str,
):
    """Filter marketplace datasets according to the selected sidebar values."""
    start_date, end_date = date_range
    filter_mask = (listings["created_at"].dt.date >= start_date) & (
        listings["created_at"].dt.date <= end_date
    )
    if category != "All":
        filter_mask &= listings["category"] == category
    if seller_id != "All":
        filter_mask &= listings["seller_id"] == seller_id

    filtered_listings = listings[filter_mask].copy()
    matching_ids = filtered_listings["listing_id"].tolist()

    filtered_bookings = bookings[
        bookings["listing_id"].isin(matching_ids)
        & (bookings["created_at"].dt.date >= start_date)
        & (bookings["created_at"].dt.date <= end_date)
    ].copy()

    filtered_events = event_logs[
        (event_logs["event_time"].dt.date >= start_date)
        & (event_logs["event_time"].dt.date <= end_date)
    ].copy()
    if category != "All":
        filtered_events = filtered_events[filtered_events["category"] == category]
    if seller_id != "All":
        filtered_events = filtered_events[filtered_events["seller_id"] == seller_id]

    return filtered_listings, filtered_bookings, filtered_events


def calculate_marketplace_metrics(
    listings: pd.DataFrame, bookings: pd.DataFrame, event_logs: pd.DataFrame
) -> dict:
    """Compute liquidity and health metrics using the filtered marketplace data."""
    completed = bookings[bookings["status"] == "completed"]
    completed_count = len(completed)
    total_listings = len(listings)
    total_sellers = listings["seller_id"].nunique() if total_listings else 0
    unique_buyers = bookings["buyer_id"].nunique()
    total_searches = len(event_logs[event_logs["event_type"] == "search_performed"])

    fill_rate = round((completed_count / total_listings) * 100, 2) if total_listings else 0.0

    buyer_seller_ratio = (
        round(unique_buyers / total_sellers, 2) if total_sellers else 0.0
    )

    time_to_match = 0.0
    if completed_count:
        merged_time = completed.merge(
            listings[["listing_id", "created_at"]],
            on="listing_id",
            how="left",
            suffixes=("_booking", "_listing"),
        )
        matched_days = (merged_time["completed_at"] - merged_time["created_at"]).dt.total_seconds().div(86400)
        time_to_match = round(matched_days.mean(), 2)

    gmv = round(completed["total_price"].sum(), 2)
    conversion = round((completed_count / total_searches) * 100, 2) if total_searches else 0.0

    activated_sellers = event_logs[event_logs["event_type"].isin(["listing_viewed", "booking_initiated", "booking_completed"])][
        "seller_id"
    ].dropna().nunique()
    activation = round((activated_sellers / total_sellers) * 100, 2) if total_sellers else 0.0

    repeat_bookings = len(
        bookings[
            bookings["buyer_id"].isin(
                bookings[bookings["status"] == "completed"]["buyer_id"].value_counts().loc[
                    lambda x: x > 1
                ].index
            )
            & (bookings["status"] == "completed")
        ]
    )
    repeat_rate = round((repeat_bookings / completed_count) * 100, 2) if completed_count else 0.0

    average_listings_per_seller = round(total_listings / total_sellers, 2) if total_sellers else 0.0
    inventory_depth = min(100.0, round((average_listings_per_seller / 10.0) * 100.0, 2))

    churn_rate = 0.0
    if total_sellers:
        sellers_with_completed = completed["seller_id"].nunique()
        churn_rate = round(((total_sellers - sellers_with_completed) / total_sellers) * 100, 2)

    health_score = round(
        0.3 * fill_rate
        + 0.2 * conversion
        + 0.2 * activation
        + 0.15 * repeat_rate
        + 0.15 * inventory_depth,
        2,
    )

    return {
        "fill_rate": fill_rate,
        "buyer_seller_ratio": buyer_seller_ratio,
        "time_to_match": time_to_match,
        "gmv": gmv,
        "conversion": conversion,
        "activation": activation,
        "repeat_rate": repeat_rate,
        "inventory_depth": inventory_depth,
        "churn_rate": churn_rate,
        "health_score": health_score,
    }


def health_status(score: float) -> str:
    """Translate a health score into a descriptive status."""
    if score >= 90:
        return "Excellent"
    if score >= 70:
        return "Healthy"
    if score >= 50:
        return "Warning"
    return "Critical"


def display_kpis(metrics: dict) -> None:
    """Render KPI cards for the top-level marketplace health indicators."""
    kpi_cols = st.columns(5)
    kpi_cols[0].metric("Fill Rate", f"{metrics['fill_rate']:.1f}%")
    kpi_cols[1].metric("GMV", f"${metrics['gmv']:,.0f}")
    kpi_cols[2].metric("Conversion", f"{metrics['conversion']:.1f}%")
    kpi_cols[3].metric("Activation", f"{metrics['activation']:.1f}%")
    kpi_cols[4].metric("Repeat Rate", f"{metrics['repeat_rate']:.1f}%")

    row2 = st.columns(4)
    row2[0].metric("Inventory Depth", f"{metrics['inventory_depth']:.1f}%")
    row2[1].metric("Buyer/Seller Ratio", f"{metrics['buyer_seller_ratio']:.2f}")
    row2[2].metric("Time to Match", f"{metrics['time_to_match']:.1f} days")
    row2[3].metric("Seller Churn", f"{metrics['churn_rate']:.1f}%")


def plot_gmv_trend(bookings: pd.DataFrame) -> go.Figure:
    """Create a GMV trend line chart using completed bookings."""
    completed = bookings[bookings["status"] == "completed"].copy()
    if completed.empty:
        return go.Figure()

    completed["date"] = completed["completed_at"].dt.date
    trend = completed.groupby("date")["total_price"].sum().reset_index()
    fig = px.area(
        trend,
        x="date",
        y="total_price",
        title="GMV Trend",
        labels={"date": "Date", "total_price": "GMV ($)"},
    )
    fig.update_traces(line_color="#1f77b4", fillcolor="rgba(31,119,180,0.2)")
    fig.update_layout(hovermode="x unified")
    return fig


def plot_listing_category_distribution(listings: pd.DataFrame, bookings: pd.DataFrame) -> go.Figure:
    """Build a category distribution chart with active and matched listing counts."""
    if listings.empty:
        return go.Figure()

    total_by_category = listings["category"].value_counts().reset_index()
    total_by_category.columns = ["category", "listing_count"]
    category_bookings = (
        bookings[bookings["status"] == "completed"]["category"].value_counts().reset_index()
    )
    category_bookings.columns = ["category", "completed_bookings"]
    merged = pd.merge(total_by_category, category_bookings, on="category", how="left").fillna(0)
    fig = px.bar(
        merged,
        x="category",
        y=["listing_count", "completed_bookings"],
        title="Listing Category Distribution",
        labels={"value": "Count", "category": "Category", "variable": "Metric"},
        barmode="group",
    )
    fig.update_layout(xaxis_tickangle=-45)
    return fig


def plot_booking_trend(bookings: pd.DataFrame) -> go.Figure:
    """Show bookings over time with completed and cancelled trend lines."""
    if bookings.empty:
        return go.Figure()

    bookings["date"] = bookings["created_at"].dt.date
    trend = (
        bookings.groupby(["date", "status"]).size().reset_index(name="count")
    )
    fig = px.line(
        trend,
        x="date",
        y="count",
        color="status",
        title="Booking Trend by Status",
        labels={"date": "Date", "count": "Booking Count", "status": "Status"},
    )
    fig.update_layout(hovermode="x unified")
    return fig


def plot_seller_activity(bookings: pd.DataFrame) -> go.Figure:
    """Display the top sellers by completed revenue and completed booking count."""
    top_sellers = (
        bookings[bookings["status"] == "completed"]
        .groupby("seller_id")
        .agg(revenue=("total_price", "sum"), bookings=("booking_id", "count"))
        .reset_index()
        .sort_values(by="revenue", ascending=False)
        .head(10)
    )
    if top_sellers.empty:
        return go.Figure()

    fig = px.bar(
        top_sellers,
        x="seller_id",
        y="revenue",
        hover_data={"bookings": True},
        title="Top Seller Activity by Revenue",
        labels={"seller_id": "Seller ID", "revenue": "Revenue ($)"},
    )
    return fig


def plot_health_gauge(health_score: float) -> go.Figure:
    """Render the marketplace health score gauge chart."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=health_score,
            title={"text": "Marketplace Health Score"},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "darkblue"},
                "bar": {"color": "#1f77b4"},
                "steps": [
                    {"range": [0, 50], "color": "#ff4d4d"},
                    {"range": [50, 70], "color": "#ffc107"},
                    {"range": [70, 90], "color": "#3cb371"},
                    {"range": [90, 100], "color": "#0b6623"},
                ],
            },
        )
    )
    fig.update_layout(height=360, margin=dict(t=30, b=0, l=0, r=0))
    return fig


def display_health_insights(metrics: dict) -> None:
    """Display health status badge and narrative summary."""
    status = health_status(metrics["health_score"])
    st.metric("Health Status", status, delta=f"{metrics['health_score']:.1f}")
    st.markdown(
        f"**Marketplace Health**: {metrics['health_score']:.1f} points — {status}. \\n        The dashboard aggregates fill rate, conversion, activation, repeat behavior, and inventory depth to surface overall platform vitality."
    )


def display_data_tables(listings: pd.DataFrame, bookings: pd.DataFrame, event_logs: pd.DataFrame) -> None:
    """Render summary tables for users, listing, bookings, and event logs."""
    with st.expander("View summary data tables"):
        st.subheader("Listings Sample")
        st.dataframe(listings.sort_values(by="created_at", ascending=False).head(10))
        st.subheader("Bookings Sample")
        st.dataframe(bookings.sort_values(by="created_at", ascending=False).head(10))
        st.subheader("Event Log Sample")
        st.dataframe(event_logs.sort_values(by="event_time", ascending=False).head(10))


def main() -> None:
    """Main entry point for the PlaceMux Marketplace Health Monitor app."""
    setup_page()
    sellers, buyers, listings, bookings, event_logs = generate_marketplace_data()

    date_range, category, seller_id = build_sidebar_filters(listings)
    filtered_listings, filtered_bookings, filtered_events = filter_data(
        listings, bookings, event_logs, date_range, category, seller_id
    )

    if filtered_listings.empty:
        st.warning("No listings matched the selected filter criteria. Adjust your filters to view marketplace analytics.")
        return

    metrics = calculate_marketplace_metrics(filtered_listings, filtered_bookings, filtered_events)

    display_kpis(metrics)
    display_health_insights(metrics)

    st.markdown("---")
    chart_col1, chart_col2 = st.columns((2, 1))
    with chart_col1:
        st.plotly_chart(plot_gmv_trend(filtered_bookings), use_container_width=True)
        st.plotly_chart(plot_booking_trend(filtered_bookings), use_container_width=True)
    with chart_col2:
        st.plotly_chart(plot_health_gauge(metrics["health_score"]), use_container_width=True)

    st.plotly_chart(plot_listing_category_distribution(filtered_listings, filtered_bookings), use_container_width=True)
    st.plotly_chart(plot_seller_activity(filtered_bookings), use_container_width=True)

    display_data_tables(filtered_listings, filtered_bookings, filtered_events)


if __name__ == "__main__":
    main()

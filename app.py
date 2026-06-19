import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Marketplace simulation settings
CATEGORY_LIST = [
    "Home Services",
    "Digital Services",
    "Experiences",
    "Goods",
    "Consulting",
]
LISTING_STATUS = ["active", "paused", "sold"]
BOOKING_STATUS = ["completed", "cancelled"]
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
    """Configure Streamlit page layout and dashboard heading."""
    st.set_page_config(
        page_title="PlaceMux Marketplace Liquidity Analytics Dashboard",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.title("PlaceMux Marketplace Liquidity Analytics Dashboard")
    st.markdown(
        "Explore marketplace liquidity, conversion, activation, repeat usage, and seller health metrics for a simulated PlaceMux marketplace."
    )


def random_date(start: datetime, end: datetime, rng: np.random.Generator) -> datetime:
    """Return a random datetime between the start and end timestamps."""
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=int(rng.integers(0, seconds + 1)))


@st.cache_data
def generate_marketplace_data(seed: int = 42):
    """Generate realistic marketplace datasets for users, sellers, listings, bookings, and events."""
    rng = np.random.default_rng(seed)
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    sellers = []
    for idx in range(1, 101):
        sellers.append(
            {
                "seller_id": f"S{idx:03d}",
                "seller_name": f"Seller {idx}",
                "seller_since": random_date(today - timedelta(days=365), today, rng).date(),
                "seller_rating": round(rng.uniform(3.5, 5.0), 2),
            }
        )
    sellers_df = pd.DataFrame(sellers)

    buyers = []
    for idx in range(1, 301):
        buyers.append(
            {
                "buyer_id": f"B{idx:03d}",
                "buyer_name": f"Buyer {idx}",
                "buyer_join_date": random_date(today - timedelta(days=365), today, rng).date(),
            }
        )
    buyers_df = pd.DataFrame(buyers)

    users = []
    for seller in sellers:
        users.append(
            {
                "user_id": seller["seller_id"],
                "user_name": seller["seller_name"],
                "role": "seller",
                "joined_date": seller["seller_since"],
            }
        )
    for buyer in buyers:
        users.append(
            {
                "user_id": buyer["buyer_id"],
                "user_name": buyer["buyer_name"],
                "role": "buyer",
                "joined_date": buyer["buyer_join_date"],
            }
        )
    users_df = pd.DataFrame(users)

    listings = []
    for idx in range(1, 501):
        seller = rng.choice(sellers_df["seller_id"].values)
        category = rng.choice(CATEGORY_LIST)
        created_at = random_date(today - timedelta(days=180), today, rng)
        listings.append(
            {
                "listing_id": f"L{idx:04d}",
                "seller_id": seller,
                "category": category,
                "title": f"{category} Package {idx}",
                "price": round(rng.uniform(25, 450), 2),
                "created_at": created_at,
                "status": rng.choice(LISTING_STATUS, p=[0.72, 0.18, 0.10]),
            }
        )
    listings_df = pd.DataFrame(listings)

    bookings = []
    for idx in range(1, 1001):
        listing = listings_df.sample(1, random_state=rng.integers(1, 100000)).iloc[0]
        buyer = buyers_df.sample(1, random_state=rng.integers(1, 100000)).iloc[0]
        created_at = random_date(listing["created_at"], today, rng)
        status = rng.choice(BOOKING_STATUS, p=[0.78, 0.22])
        completed_at = created_at + timedelta(days=int(rng.integers(0, 11))) if status == "completed" else None
        quantity = int(rng.integers(1, 4))
        total_price = round(listing["price"] * quantity * float(rng.uniform(0.92, 1.08)), 2)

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
    event_id = 1

    for _, listing in listings_df.iterrows():
        event_logs.append(
            {
                "event_id": f"EV{event_id:06d}",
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
        event_id += 1

        for _ in range(int(rng.integers(3, 12))):
            event_logs.append(
                {
                    "event_id": f"EV{event_id:06d}",
                    "event_type": "listing_viewed",
                    "seller_id": listing["seller_id"],
                    "buyer_id": rng.choice(buyers_df["buyer_id"].values),
                    "listing_id": listing["listing_id"],
                    "category": listing["category"],
                    "event_time": random_date(listing["created_at"], today, rng),
                    "search_term": None,
                    "booking_id": None,
                    "value": listing["price"],
                }
            )
            event_id += 1

    for _ in range(1200):
        buyer = buyers_df.sample(1, random_state=rng.integers(1, 100000)).iloc[0]
        category = rng.choice(CATEGORY_LIST)
        event_logs.append(
            {
                "event_id": f"EV{event_id:06d}",
                "event_type": "search_performed",
                "seller_id": None,
                "buyer_id": buyer["buyer_id"],
                "listing_id": None,
                "category": category,
                "event_time": random_date(today - timedelta(days=180), today, rng),
                "search_term": f"{category.lower()} services",
                "booking_id": None,
                "value": None,
            }
        )
        event_id += 1

    for _, booking in bookings_df.iterrows():
        event_logs.append(
            {
                "event_id": f"EV{event_id:06d}",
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
        event_id += 1

        if booking["status"] == "completed":
            event_logs.append(
                {
                    "event_id": f"EV{event_id:06d}",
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
                    "event_id": f"EV{event_id:06d}",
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
        event_id += 1

    repeat_buyers = (
        bookings_df[bookings_df["status"] == "completed"]["buyer_id"].value_counts().loc[lambda x: x > 1].index
    )
    for buyer_id in repeat_buyers:
        buyer_bookings = bookings_df[
            (bookings_df["buyer_id"] == buyer_id) & (bookings_df["status"] == "completed")
        ].sort_values("completed_at")
        if len(buyer_bookings) > 1:
            repeat_booking = buyer_bookings.iloc[1]
            event_logs.append(
                {
                    "event_id": f"EV{event_id:06d}",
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
            event_id += 1

    event_logs_df = pd.DataFrame(event_logs)
    event_logs_df["event_time"] = pd.to_datetime(event_logs_df["event_time"])
    event_logs_df = event_logs_df.sort_values("event_time").reset_index(drop=True)

    return users_df, sellers_df, buyers_df, listings_df, bookings_df, event_logs_df


def build_sidebar_filters(listings: pd.DataFrame):
    """Create dashboard sidebar filters for date, category, and seller selection."""
    st.sidebar.header("Filters")
    min_date = listings["created_at"].min().date()
    max_date = listings["created_at"].max().date()
    date_range = st.sidebar.date_input(
        "Date range",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date,
    )
    if len(date_range) != 2:
        date_range = [min_date, max_date]

    categories = ["All"] + sorted(listings["category"].unique())
    category = st.sidebar.selectbox("Listing category", categories)

    sellers = ["All"] + sorted(listings["seller_id"].unique())
    seller_id = st.sidebar.selectbox("Seller ID", sellers)

    return date_range, category, seller_id


def filter_data(
    listings: pd.DataFrame,
    bookings: pd.DataFrame,
    event_logs: pd.DataFrame,
    date_range,
    category: str,
    seller_id: str,
):
    """Apply sidebar filters and return filtered marketplace datasets."""
    start_date, end_date = date_range
    listing_mask = (
        listings["created_at"].dt.date >= start_date
    ) & (
        listings["created_at"].dt.date <= end_date
    )
    if category != "All":
        listing_mask &= listings["category"] == category
    if seller_id != "All":
        listing_mask &= listings["seller_id"] == seller_id

    filtered_listings = listings[listing_mask].copy()
    filtered_listing_ids = filtered_listings["listing_id"].tolist()

    booking_mask = bookings["listing_id"].isin(filtered_listing_ids)
    booking_mask &= bookings["created_at"].dt.date.between(start_date, end_date)
    filtered_bookings = bookings[booking_mask].copy()

    event_mask = event_logs["event_time"].dt.date.between(start_date, end_date)
    filtered_events = event_logs[event_mask].copy()
    if category != "All":
        filtered_events = filtered_events[filtered_events["category"] == category]
    if seller_id != "All":
        filtered_events = filtered_events[filtered_events["seller_id"] == seller_id]

    return filtered_listings, filtered_bookings, filtered_events


def calculate_marketplace_metrics(
    listings: pd.DataFrame, bookings: pd.DataFrame, event_logs: pd.DataFrame
) -> dict:
    """Calculate liquidity and marketplace health metrics from filtered data."""
    completed = bookings[bookings["status"] == "completed"].copy()
    total_listings = len(listings)
    total_sellers = listings["seller_id"].nunique() if total_listings else 0
    unique_buyers = bookings["buyer_id"].nunique()
    total_searches = len(event_logs[event_logs["event_type"] == "search_performed"])

    fill_rate = round((len(completed) / total_listings) * 100, 2) if total_listings else 0.0
    buyer_seller_ratio = round(unique_buyers / total_sellers, 2) if total_sellers else 0.0

    time_to_match = 0.0
    if not completed.empty:
        merged = completed.merge(
            listings[["listing_id", "created_at"]],
            on="listing_id",
            how="left",
            suffixes=("_booking", "_listing"),
        )
        matched_days = (
            merged["completed_at"] - merged["created_at_listing"]
        ).dt.total_seconds() / 86400
        time_to_match = round(matched_days.mean(), 2)

    gmv = round(completed["total_price"].sum(), 2)
    conversion = round((len(completed) / total_searches) * 100, 2) if total_searches else 0.0

    activated_sellers = event_logs[
        event_logs["event_type"].isin(["listing_viewed", "booking_initiated", "booking_completed"])
    ]["seller_id"].dropna().nunique()
    activation = round((activated_sellers / total_sellers) * 100, 2) if total_sellers else 0.0

    repeat_buyer_ids = bookings[bookings["status"] == "completed"]["buyer_id"].value_counts()
    repeat_buyer_ids = repeat_buyer_ids[repeat_buyer_ids > 1].index
    repeat_count = bookings[
        (bookings["buyer_id"].isin(repeat_buyer_ids)) & (bookings["status"] == "completed")
    ].shape[0]
    repeat_rate = round((repeat_count / len(completed)) * 100, 2) if len(completed) else 0.0

    average_listings = round(total_listings / total_sellers, 2) if total_sellers else 0.0
    inventory_depth = min(100.0, round((average_listings / 10) * 100, 2))

    churn_rate = 0.0
    if total_sellers:
        sellers_with_sales = completed["seller_id"].nunique()
        churn_rate = round(((total_sellers - sellers_with_sales) / total_sellers) * 100, 2)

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
    """Convert a numeric health score into a descriptive status."""
    if score >= 90:
        return "Excellent"
    if score >= 70:
        return "Healthy"
    if score >= 50:
        return "Warning"
    return "Critical"


def build_kpi_cards(metrics: dict) -> None:
    """Render high-level metrics as Streamlit KPI cards."""
    top_row = st.columns(5)
    top_row[0].metric("Fill Rate", f"{metrics['fill_rate']:.1f}%")
    top_row[1].metric("GMV", f"${metrics['gmv']:,.0f}")
    top_row[2].metric("Conversion", f"{metrics['conversion']:.1f}%")
    top_row[3].metric("Activation", f"{metrics['activation']:.1f}%")
    top_row[4].metric("Repeat Rate", f"{metrics['repeat_rate']:.1f}%")

    bottom_row = st.columns(4)
    bottom_row[0].metric("Inventory Depth", f"{metrics['inventory_depth']:.1f}%")
    bottom_row[1].metric("Buyer/Seller Ratio", f"{metrics['buyer_seller_ratio']:.2f}")
    bottom_row[2].metric("Time to Match", f"{metrics['time_to_match']:.1f} days")
    bottom_row[3].metric("Seller Churn", f"{metrics['churn_rate']:.1f}%")


def plot_gmv_chart(bookings: pd.DataFrame) -> go.Figure:
    """Create a Plotly area chart for GMV over time."""
    completed = bookings[bookings["status"] == "completed"].copy()
    if completed.empty:
        return go.Figure()

    completed["date"] = completed["completed_at"].dt.date
    daily_gmv = completed.groupby("date")["total_price"].sum().reset_index()
    fig = px.area(
        daily_gmv,
        x="date",
        y="total_price",
        title="GMV Trend",
        labels={"date": "Date", "total_price": "GMV ($)"},
    )
    fig.update_traces(line_color="#0b69a3", fillcolor="rgba(11,105,163,0.2)")
    fig.update_layout(hovermode="x unified", margin=dict(t=50, l=40, r=30, b=40))
    return fig


def plot_category_distribution(listings: pd.DataFrame, bookings: pd.DataFrame) -> go.Figure:
    """Build a category distribution chart for listings and completed bookings."""
    if listings.empty:
        return go.Figure()

    listing_counts = listings["category"].value_counts().reset_index()
    listing_counts.columns = ["category", "listings"]
    booking_counts = (
        bookings[bookings["status"] == "completed"]["category"].value_counts().reset_index()
    )
    booking_counts.columns = ["category", "completed_bookings"]
    summary = pd.merge(listing_counts, booking_counts, on="category", how="left").fillna(0)

    fig = px.bar(
        summary,
        x="category",
        y=["listings", "completed_bookings"],
        title="Listing Category Distribution",
        labels={"value": "Count", "category": "Category", "variable": "Metric"},
        barmode="group",
    )
    fig.update_layout(xaxis_tickangle=-45, margin=dict(t=50, l=40, r=30, b=70))
    return fig


def plot_booking_trends(bookings: pd.DataFrame) -> go.Figure:
    """Render booking volume trends by status."""
    if bookings.empty:
        return go.Figure()

    bookings["date"] = bookings["created_at"].dt.date
    trend = bookings.groupby(["date", "status"]).size().reset_index(name="count")
    fig = px.line(
        trend,
        x="date",
        y="count",
        color="status",
        title="Booking Trend by Status",
        labels={"date": "Date", "count": "Bookings", "status": "Status"},
    )
    fig.update_layout(hovermode="x unified", margin=dict(t=50, l=40, r=30, b=40))
    return fig


def plot_seller_activity(bookings: pd.DataFrame) -> go.Figure:
    """Show top seller revenue performance in the selected filter context."""
    top_sellers = (
        bookings[bookings["status"] == "completed"]
        .groupby("seller_id")
        .agg(revenue=("total_price", "sum"), completed_bookings=("booking_id", "count"))
        .reset_index()
        .sort_values("revenue", ascending=False)
        .head(10)
    )
    if top_sellers.empty:
        return go.Figure()

    fig = px.bar(
        top_sellers,
        x="seller_id",
        y="revenue",
        hover_data={"completed_bookings": True},
        title="Top Seller Activity",
        labels={"seller_id": "Seller", "revenue": "Revenue ($)"},
    )
    fig.update_layout(margin=dict(t=50, l=40, r=30, b=40))
    return fig


def plot_health_gauge(health_score: float) -> go.Figure:
    """Render the marketplace health score gauge."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=health_score,
            title={"text": "Marketplace Health Score"},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "darkblue"},
                "bar": {"color": "#0b69a3"},
                "steps": [
                    {"range": [0, 50], "color": "#f45b69"},
                    {"range": [50, 70], "color": "#f4c542"},
                    {"range": [70, 90], "color": "#4caf50"},
                    {"range": [90, 100], "color": "#165d36"},
                ],
            },
        )
    )
    fig.update_layout(height=360, margin=dict(t=30, b=0, l=0, r=0))
    return fig


def display_insights(metrics: dict) -> None:
    """Show the overall health status and a short executive summary."""
    status = health_status(metrics["health_score"])
    st.metric("Health Status", status, delta=f"{metrics['health_score']:.1f}")
    st.markdown(
        f"The PlaceMux marketplace is currently in **{status}** condition with a composite health score of **{metrics['health_score']:.1f}**. "
        "This score blends fill rate, demand conversion, supplier activation, repeat usage, and inventory depth into one liquidity indicator."
    )


def display_data_snapshot(
    users: pd.DataFrame,
    sellers: pd.DataFrame,
    listings: pd.DataFrame,
    bookings: pd.DataFrame,
    event_logs: pd.DataFrame,
) -> None:
    """Provide expandable summary tables for the underlying datasets."""
    with st.expander("Data snapshot and sample rows"):
        st.subheader("Users")
        st.dataframe(users.sample(min(10, len(users))).reset_index(drop=True))
        st.subheader("Sellers")
        st.dataframe(sellers.sample(min(10, len(sellers))).reset_index(drop=True))
        st.subheader("Listings")
        st.dataframe(listings.sort_values(by="created_at", ascending=False).head(10))
        st.subheader("Bookings")
        st.dataframe(bookings.sort_values(by="created_at", ascending=False).head(10))
        st.subheader("Event Logs")
        st.dataframe(event_logs.sort_values(by="event_time", ascending=False).head(10))


def main() -> None:
    """Main Streamlit application entrypoint."""
    setup_page()
    users_df, sellers_df, buyers_df, listings_df, bookings_df, event_logs_df = generate_marketplace_data()

    date_range, category, seller_id = build_sidebar_filters(listings_df)
    filtered_listings, filtered_bookings, filtered_events = filter_data(
        listings_df, bookings_df, event_logs_df, date_range, category, seller_id
    )

    if filtered_listings.empty:
        st.warning("No listings match the selected filters. Adjust the date range, category, or seller selection.")
        return

    metrics = calculate_marketplace_metrics(filtered_listings, filtered_bookings, filtered_events)

    build_kpi_cards(metrics)
    display_insights(metrics)

    st.markdown("---")
    left_col, right_col = st.columns((2, 1))
    with left_col:
        st.plotly_chart(plot_gmv_chart(filtered_bookings), use_container_width=True)
        st.plotly_chart(plot_booking_trends(filtered_bookings), use_container_width=True)
    with right_col:
        st.plotly_chart(plot_health_gauge(metrics["health_score"]), use_container_width=True)

    st.plotly_chart(plot_category_distribution(filtered_listings, filtered_bookings), use_container_width=True)
    st.plotly_chart(plot_seller_activity(filtered_bookings), use_container_width=True)

    display_data_snapshot(users_df, sellers_df, filtered_listings, filtered_bookings, filtered_events)


if __name__ == "__main__":
    main()

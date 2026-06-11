"""
Streamlit dashboard for the Web Scraping Capstone Project.

Run:
    streamlit run streamlit_app.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


DB_PATH = Path("db/capstone.db")

# Books to Scrape prices are originally in British pounds.
# This fixed conversion displays prices in USD for the dashboard.
GBP_TO_USD = 1.33817


st.set_page_config(
    page_title="Books Web Scraping Capstone Dashboard",
    page_icon="📚",
    layout="wide",
)


@st.cache_data
def load_books(db_path: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query("SELECT * FROM books_clean", conn)


@st.cache_data
def load_category_summary(db_path: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query("SELECT * FROM category_summary", conn)


st.title("📚 Web Scraping Capstone Dashboard")
st.markdown(
    """
    This dashboard uses data collected from a Selenium web scraper, cleaned with Pandas,
    saved as CSV files, imported into a SQLite database, and visualized with Streamlit and Plotly.

    **Note:** The original scraped prices were listed in British pounds, but this dashboard displays
    prices in U.S. dollars using a fixed conversion rate.
    """
)

if not DB_PATH.exists():
    st.error(
        "Could not find db/capstone.db. Run `python clean_data.py` and `python capstone_db_loader.py` first."
    )
    st.stop()

books = load_books(str(DB_PATH))
category_summary = load_category_summary(str(DB_PATH))

# Convert GBP to USD for dashboard display.
books["price_usd"] = (books["price_gbp"] * GBP_TO_USD).round(2)

st.sidebar.header("Dashboard Filters")

categories = sorted(books["category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Select categories",
    options=categories,
    default=categories,
)

price_min = float(books["price_usd"].min())
price_max = float(books["price_usd"].max())
selected_price = st.sidebar.slider(
    "Price range ($)",
    min_value=price_min,
    max_value=price_max,
    value=(price_min, price_max),
)

rating_min = int(books["rating_number"].min())
rating_max = int(books["rating_number"].max())
selected_rating = st.sidebar.slider(
    "Rating range",
    min_value=rating_min,
    max_value=rating_max,
    value=(rating_min, rating_max),
)

stock_option = st.sidebar.selectbox(
    "Availability",
    ["All", "In stock only", "Out of stock only"],
)

search_text = st.sidebar.text_input("Search book title")

filtered = books.copy()

if selected_categories:
    filtered = filtered[filtered["category"].isin(selected_categories)]

filtered = filtered[
    (filtered["price_usd"] >= selected_price[0])
    & (filtered["price_usd"] <= selected_price[1])
    & (filtered["rating_number"] >= selected_rating[0])
    & (filtered["rating_number"] <= selected_rating[1])
]

if stock_option == "In stock only":
    filtered = filtered[filtered["is_in_stock"].astype(str).isin(["True", "1", "true"])]
elif stock_option == "Out of stock only":
    filtered = filtered[~filtered["is_in_stock"].astype(str).isin(["True", "1", "true"])]

if search_text.strip():
    filtered = filtered[
        filtered["title"].astype(str).str.contains(search_text.strip(), case=False, na=False)
    ]

st.subheader("Key Metrics")
col1, col2, col3, col4 = st.columns(4)

col1.metric("Books shown", f"{len(filtered):,}")
col2.metric("Categories shown", f"{filtered['category'].nunique():,}" if not filtered.empty else "0")
col3.metric("Average price", f"${filtered['price_usd'].mean():.2f}" if not filtered.empty else "N/A")
col4.metric("Average rating", f"{filtered['rating_number'].mean():.2f}" if not filtered.empty else "N/A")

if filtered.empty:
    st.warning("No rows match your current filters.")
    st.stop()

st.subheader("Visualization 1: Price Distribution")
fig_price = px.histogram(
    filtered,
    x="price_usd",
    nbins=20,
    title="Distribution of Book Prices",
    labels={"price_usd": "Price ($)", "count": "Number of books"},
)
st.plotly_chart(fig_price, use_container_width=True)

st.subheader("Visualization 2: Book Count by Rating")
rating_counts = (
    filtered.groupby("rating_number", as_index=False)
    .agg(book_count=("title", "count"), avg_price_usd=("price_usd", "mean"))
    .sort_values("rating_number")
)
fig_rating = px.bar(
    rating_counts,
    x="rating_number",
    y="book_count",
    hover_data=["avg_price_usd"],
    title="Book Count by Rating",
    labels={
        "rating_number": "Rating",
        "book_count": "Number of books",
        "avg_price_usd": "Average price ($)",
    },
)
st.plotly_chart(fig_rating, use_container_width=True)

st.subheader("Visualization 3: Average Price by Category")
filtered_category_summary = (
    filtered.groupby("category", as_index=False)
    .agg(
        book_count=("title", "count"),
        avg_price_usd=("price_usd", "mean"),
        avg_rating=("rating_number", "mean"),
    )
    .round(2)
    .sort_values("avg_price_usd", ascending=False)
)
fig_category = px.bar(
    filtered_category_summary.head(15),
    x="category",
    y="avg_price_usd",
    hover_data=["book_count", "avg_rating"],
    title="Average Price by Category",
    labels={
        "category": "Category",
        "avg_price_usd": "Average price ($)",
        "book_count": "Book count",
        "avg_rating": "Average rating",
    },
)
st.plotly_chart(fig_category, use_container_width=True)

st.subheader("Visualization 4: Price vs. Rating")
fig_scatter = px.scatter(
    filtered,
    x="rating_number",
    y="price_usd",
    color="category",
    hover_name="title",
    hover_data=["price_bucket", "availability", "title_word_count"],
    title="Book Price Compared with Rating",
    labels={
        "rating_number": "Rating",
        "price_usd": "Price ($)",
        "category": "Category",
    },
)
st.plotly_chart(fig_scatter, use_container_width=True)

st.subheader("Cleaned Data Preview")
st.dataframe(
    filtered[
        [
            "title",
            "category",
            "price_usd",
            "rating_number",
            "availability",
            "price_bucket",
            "title_word_count",
            "product_url",
        ]
    ],
    use_container_width=True,
)

st.subheader("Insights")
highest_price_category = filtered_category_summary.iloc[0]["category"]
most_common_rating = rating_counts.sort_values("book_count", ascending=False).iloc[0]["rating_number"]

st.markdown(
    f"""
    - The dashboard currently shows **{len(filtered):,} books** after filters.
    - The category with the highest average price in the current filtered view is **{highest_price_category}**.
    - The most common rating in the filtered view is **{most_common_rating} stars**.
    - The dashboard supports interactive exploration through category, price, rating, stock, and title-search filters.
    """
)

csv_download = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered data as CSV",
    data=csv_download,
    file_name="filtered_books_data.csv",
    mime="text/csv",
)
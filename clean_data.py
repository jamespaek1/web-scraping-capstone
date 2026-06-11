"""
Clean and transform scraped book data.

Run:
    python clean_data.py

Outputs:
    data/clean/books_clean.csv
    data/clean/category_summary.csv
    capstone_csvs/books_clean.csv
    capstone_csvs/category_summary.csv
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pandas as pd


RAW_CSV = Path("data/raw/books_raw.csv")
CLEAN_DIR = Path("data/clean")
CAPSTONE_CSV_DIR = Path("capstone_csvs")

BOOKS_CLEAN_CSV = CLEAN_DIR / "books_clean.csv"
CATEGORY_SUMMARY_CSV = CLEAN_DIR / "category_summary.csv"
QUALITY_REPORT = CLEAN_DIR / "data_quality_report.txt"

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def parse_price(value: object) -> float | None:
    if pd.isna(value):
        return None

    cleaned = re.sub(r"[^0-9.]", "", str(value))
    return float(cleaned) if cleaned else None


def make_price_bucket(price: float | None) -> str:
    if pd.isna(price):
        return "Unknown"
    if price < 20:
        return "Budget"
    if price < 40:
        return "Mid-range"
    if price < 55:
        return "Premium"
    return "Luxury"


def clean_books() -> pd.DataFrame:
    if not RAW_CSV.exists():
        raise FileNotFoundError(
            f"Could not find {RAW_CSV}. Run scraper.py first, or keep the included sample raw data."
        )

    raw_df = pd.read_csv(RAW_CSV)
    before_rows = len(raw_df)
    before_missing = raw_df.isna().sum()

    df = raw_df.copy()

    text_columns = [
        "title",
        "price_text",
        "availability",
        "rating_text",
        "category",
        "product_url",
        "page_url",
        "scraped_at_utc",
    ]

    for column in text_columns:
        if column in df.columns:
            df[column] = df[column].fillna("").astype(str).str.strip()

    # Remove malformed rows without a title.
    df = df[df["title"].str.len() > 0].copy()

    # Remove duplicates.
    df = df.drop_duplicates()
    if "product_url" in df.columns:
        df = df.drop_duplicates(subset=["product_url"])
    df = df.drop_duplicates(subset=["title", "category"])

    # Transform fields.
    df["price_gbp"] = df["price_text"].apply(parse_price)
    df["rating_number"] = df["rating_text"].map(RATING_MAP)
    df["is_in_stock"] = df["availability"].str.lower().str.contains("in stock", na=False)
    df["title_word_count"] = df["title"].str.split().str.len()
    df["title_character_count"] = df["title"].str.len()
    df["price_bucket"] = df["price_gbp"].apply(make_price_bucket)

    # Drop rows that cannot support analysis.
    df = df.dropna(subset=["price_gbp", "rating_number"]).copy()

    # Put columns in a clean order.
    ordered_columns = [
        "title",
        "category",
        "price_gbp",
        "availability",
        "is_in_stock",
        "rating_text",
        "rating_number",
        "product_url",
        "title_word_count",
        "title_character_count",
        "price_bucket",
        "scraped_at_utc",
    ]
    df = df[[column for column in ordered_columns if column in df.columns]]

    # Create an aggregated table for the database/dashboard.
    category_summary = (
        df.groupby("category", as_index=False)
        .agg(
            book_count=("title", "count"),
            avg_price_gbp=("price_gbp", "mean"),
            avg_rating=("rating_number", "mean"),
            total_price_gbp=("price_gbp", "sum"),
        )
        .round(2)
        .sort_values("avg_price_gbp", ascending=False)
    )

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    CAPSTONE_CSV_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(BOOKS_CLEAN_CSV, index=False)
    category_summary.to_csv(CATEGORY_SUMMARY_CSV, index=False)

    shutil.copy(BOOKS_CLEAN_CSV, CAPSTONE_CSV_DIR / "books_clean.csv")
    shutil.copy(CATEGORY_SUMMARY_CSV, CAPSTONE_CSV_DIR / "category_summary.csv")

    report_lines = [
        "Data Cleaning Quality Report",
        "=" * 35,
        f"Rows before cleaning: {before_rows}",
        f"Rows after cleaning: {len(df)}",
        f"Rows removed: {before_rows - len(df)}",
        "",
        "Missing values before cleaning:",
        before_missing.to_string(),
        "",
        "Missing values after cleaning:",
        df.isna().sum().to_string(),
        "",
        "Transformations completed:",
        "- Converted price text into numeric price_gbp.",
        "- Converted rating text into numeric rating_number.",
        "- Created is_in_stock boolean field.",
        "- Created title_word_count.",
        "- Created title_character_count.",
        "- Created price_bucket.",
        "- Removed duplicate and malformed rows.",
        "- Created category_summary aggregation table.",
    ]

    QUALITY_REPORT.write_text("\n".join(report_lines), encoding="utf-8")
    print("\n".join(report_lines))
    print(f"\nSaved clean data to {BOOKS_CLEAN_CSV}")
    print(f"Saved category summary to {CATEGORY_SUMMARY_CSV}")
    print(f"Copied clean CSVs into {CAPSTONE_CSV_DIR}/")

    return df


if __name__ == "__main__":
    clean_books()

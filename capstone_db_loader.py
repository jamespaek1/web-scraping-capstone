"""
Load cleaned/transformed capstone CSV files into a SQLite database.

This satisfies the database portion:
- Import each cleaned CSV into a separate SQLite table.
- Save the transformed capstone data into db/capstone.db.

Run:
    python capstone_db_loader.py
"""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pandas as pd


CSV_FOLDER = Path("capstone_csvs")
DB_PATH = Path("db/capstone.db")


def clean_column_name(column_name: str) -> str:
    column_name = str(column_name).strip().lower()
    column_name = re.sub(r"[^a-z0-9]+", "_", column_name)
    column_name = column_name.strip("_")
    return column_name or "unnamed_column"


def table_name_from_file(csv_path: Path) -> str:
    table_name = csv_path.stem.strip().lower()
    table_name = re.sub(r"[^a-z0-9]+", "_", table_name)
    table_name = table_name.strip("_")
    if table_name and table_name[0].isdigit():
        table_name = f"table_{table_name}"
    return table_name or "imported_table"


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, int, int]:
    before_rows = len(df)

    df = df.copy()
    df.columns = [clean_column_name(column) for column in df.columns]

    df = df.dropna(how="all")
    df = df.drop_duplicates()

    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].astype(str).str.strip()
        df[column] = df[column].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    after_rows = len(df)
    return df, before_rows, after_rows


def load_csvs_to_sqlite() -> None:
    if not CSV_FOLDER.exists():
        raise FileNotFoundError(
            f"Could not find {CSV_FOLDER}. Run clean_data.py first or create this folder."
        )

    csv_files = sorted(CSV_FOLDER.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {CSV_FOLDER}.")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        for csv_path in csv_files:
            table_name = table_name_from_file(csv_path)
            raw_df = pd.read_csv(csv_path)
            clean_df, before_rows, after_rows = clean_dataframe(raw_df)

            clean_df.to_sql(table_name, conn, if_exists="replace", index=False)

            print(f"Imported {csv_path.name} into table '{table_name}'")
            print(f"Rows before database cleaning: {before_rows}")
            print(f"Rows after database cleaning:  {after_rows}")
            print(f"Columns: {list(clean_df.columns)}")
            print("-" * 50)

        # Helpful indexes for dashboard filtering.
        table_names = [
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table';"
            ).fetchall()
        ]

        if "books_clean" in table_names:
            conn.execute("CREATE INDEX IF NOT EXISTS idx_books_category ON books_clean(category);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_books_rating ON books_clean(rating_number);")

        conn.commit()

    print(f"Capstone database created at {DB_PATH}")


if __name__ == "__main__":
    load_csvs_to_sqlite()

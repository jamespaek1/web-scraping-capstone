# Web Scraping Capstone Project

## Project Summary

This project demonstrates a full local data scraping workflow:

1. Scrape data from the web with Selenium.
2. Save raw data as CSV and JSON.
3. Clean and transform the raw data with Pandas.
4. Save cleaned/transformed CSV files.
5. Import each cleaned CSV into a separate SQLite table.
6. Build an interactive Streamlit dashboard from the SQLite database.

The project uses book listing data from Books to Scrape, a practice website designed for web scraping.

## Files

```text
.
├── scraper.py
├── clean_data.py
├── capstone_db_loader.py
├── streamlit_app.py
├── requirements.txt
├── README.md
├── service_urls.txt
├── data/
│   ├── raw/
│   │   ├── books_raw.csv
│   │   └── books_raw.json
│   └── clean/
│       ├── books_clean.csv
│       ├── category_summary.csv
│       └── data_quality_report.txt
├── capstone_csvs/
│   ├── books_clean.csv
│   └── category_summary.csv
└── db/
    └── capstone.db
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows Git Bash:

```bash
source .venv/Scripts/activate
```

## Run the Project

The project already includes sample raw data, cleaned data, and a built SQLite database so the dashboard can run immediately.

To run the dashboard:

```bash
streamlit run streamlit_app.py
```

To rerun the full workflow:

```bash
python scraper.py --max-pages 3
python clean_data.py
python capstone_db_loader.py
streamlit run streamlit_app.py
```

To scrape the full Books to Scrape site:

```bash
python scraper.py
python clean_data.py
python capstone_db_loader.py
```

## Database

The SQLite database is located at:

```text
db/capstone.db
```

It contains two tables:

- `books_clean`
- `category_summary`

## Data Cleaning and Transformation

The cleaning script:

- Loads raw scraped data into a Pandas DataFrame.
- Cleans missing, duplicate, and malformed rows.
- Converts price text into a numeric `price_gbp` column.
- Converts star rating text into a numeric `rating_number` column.
- Creates an `is_in_stock` boolean column.
- Creates `title_word_count`.
- Creates `title_character_count`.
- Creates `price_bucket`.
- Creates a grouped `category_summary` table.

## Dashboard Features

The Streamlit dashboard includes:

- Category filter
- Price range slider
- Rating range slider
- Stock-status dropdown
- Title search
- Key metrics
- Price distribution chart
- Book count by rating chart
- Average price by category chart
- Price vs. rating scatter plot
- Cleaned data preview
- CSV download button

## Rubric Checklist

### Web Scraping

- [x] Uses Selenium.
- [x] Handles missing tags with helper functions.
- [x] Handles pagination using the next-page button.
- [x] Uses a user-agent header.
- [x] Saves raw data as CSV and JSON.
- [x] Avoids duplicate records.

### Data Cleaning and Transformation

- [x] Loads raw data into a Pandas DataFrame.
- [x] Cleans missing, duplicate, and malformed entries.
- [x] Applies transformations and filters.
- [x] Shows before/after cleaning in `data_quality_report.txt`.
- [x] Saves clean/transformed data into a SQLite database.

### Dashboard

- [x] Built with Streamlit.
- [x] Includes at least three visualizations.
- [x] Includes interactive filters.
- [x] Visualizations respond to filters.
- [x] Provides titles, descriptions, and instructions.

## Deployment

Deploy the app to Streamlit Community Cloud.

Main file path:

```text
streamlit_app.py
```

After deployment, paste the app URL into:

```text
service_urls.txt
```

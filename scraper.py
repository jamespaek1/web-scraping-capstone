"""
Selenium web scraper for the Local Data Scraping Capstone Project.

Data source:
    https://books.toscrape.com/

Run:
    python scraper.py

Fast test:
    python scraper.py --max-pages 3
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


BASE_URL = "https://books.toscrape.com/"
RAW_CSV = Path("data/raw/books_raw.csv")
RAW_JSON = Path("data/raw/books_raw.json")


@dataclass
class BookRecord:
    title: str
    price_text: str
    availability: str
    rating_text: str
    category: str
    product_url: str
    page_url: str
    scraped_at_utc: str


def build_driver(show_browser: bool = False) -> webdriver.Chrome:
    chrome_options = Options()

    if not show_browser:
        chrome_options.add_argument("--headless=new")

    chrome_options.add_argument("--window-size=1400,1000")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument(
        "--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
    )

    return webdriver.Chrome(options=chrome_options)


def safe_text(parent, selector: str, default: str = "") -> str:
    try:
        return parent.find_element(By.CSS_SELECTOR, selector).text.strip()
    except NoSuchElementException:
        return default


def safe_attribute(parent, selector: str, attribute: str, default: str = "") -> str:
    try:
        value = parent.find_element(By.CSS_SELECTOR, selector).get_attribute(attribute)
        return value.strip() if value else default
    except NoSuchElementException:
        return default


def extract_rating(card) -> str:
    try:
        classes = card.find_element(By.CSS_SELECTOR, "p.star-rating").get_attribute("class")
    except NoSuchElementException:
        return "Unknown"

    for rating in ["One", "Two", "Three", "Four", "Five"]:
        if rating in classes:
            return rating

    return "Unknown"


def get_category_from_breadcrumb(driver) -> str:
    try:
        crumbs = driver.find_elements(By.CSS_SELECTOR, "ul.breadcrumb li")
        if len(crumbs) >= 3:
            return crumbs[-1].text.strip()
    except NoSuchElementException:
        pass
    return "All Books"


def scrape_page(driver, url: str) -> tuple[list[BookRecord], str | None]:
    driver.get(url)
    WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod"))
    )

    category = get_category_from_breadcrumb(driver)
    cards = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
    scraped_at = datetime.now(timezone.utc).isoformat()

    records: list[BookRecord] = []
    for card in cards:
        title = safe_attribute(card, "h3 a", "title")
        price_text = safe_text(card, "p.price_color")
        availability = safe_text(card, "p.availability")
        rating_text = extract_rating(card)
        product_href = safe_attribute(card, "h3 a", "href")
        product_url = urljoin(url, product_href) if product_href else ""

        records.append(
            BookRecord(
                title=title,
                price_text=price_text,
                availability=availability,
                rating_text=rating_text,
                category=category,
                product_url=product_url,
                page_url=url,
                scraped_at_utc=scraped_at,
            )
        )

    try:
        next_href = driver.find_element(By.CSS_SELECTOR, "li.next a").get_attribute("href")
        next_url = next_href if next_href else None
    except NoSuchElementException:
        next_url = None

    return records, next_url


def save_records(records: list[BookRecord]) -> None:
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    rows = [asdict(record) for record in records]

    with RAW_CSV.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(BookRecord.__dataclass_fields__.keys()))
        writer.writeheader()
        writer.writerows(rows)

    with RAW_JSON.open("w", encoding="utf-8") as json_file:
        json.dump(rows, json_file, indent=2, ensure_ascii=False)

    print(f"Saved {len(rows):,} raw rows to {RAW_CSV} and {RAW_JSON}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape Books to Scrape listing data.")
    parser.add_argument("--max-pages", type=int, default=None, help="Limit pages for a faster test run.")
    parser.add_argument("--delay", type=float, default=0.5, help="Delay between page requests.")
    parser.add_argument("--show-browser", action="store_true", help="Show browser instead of headless mode.")
    args = parser.parse_args()

    driver = build_driver(show_browser=args.show_browser)
    records: list[BookRecord] = []

    try:
        current_url = BASE_URL
        page_count = 0

        while current_url:
            page_count += 1
            if args.max_pages is not None and page_count > args.max_pages:
                break

            print(f"Scraping page {page_count}: {current_url}")

            try:
                page_records, current_url = scrape_page(driver, current_url)
            except TimeoutException:
                print(f"Timed out while scraping {current_url}. Stopping.")
                break

            records.extend(page_records)
            time.sleep(args.delay)

    finally:
        driver.quit()

    # Avoid duplicates from repeated page visits.
    unique_records: dict[str, BookRecord] = {}
    for record in records:
        key = record.product_url or f"{record.title}-{record.price_text}"
        unique_records[key] = record

    save_records(list(unique_records.values()))


if __name__ == "__main__":
    main()

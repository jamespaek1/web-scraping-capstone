# Short Presentation Script

Hi, my name is James Paek. This is my local web scraping capstone project.

I built a Selenium scraper that collects book listing data from Books to Scrape. The scraper collects the title, price, stock status, rating, category, product URL, and page URL. The raw data is saved as both CSV and JSON.

After scraping, I clean and transform the data with Pandas. I remove duplicate and malformed rows, convert price text into a numeric price column, convert rating text into numbers, create an in-stock field, and create extra features like title word count, title character count, and price bucket.

I also save the clean data into CSV files and import each cleaned CSV into a separate SQLite table. The database is stored as db/capstone.db and includes a books table and a category summary table.

The Streamlit dashboard reads from the SQLite database. It includes filters for category, price range, rating range, stock status, and title search. The dashboard includes a price distribution chart, a book count by rating chart, an average price by category chart, and a price versus rating scatter plot.

One insight is that prices vary across categories. Another insight is that ratings are spread across one to five stars. A third insight is that filters make the dashboard more useful because users can explore specific categories, price ranges, or ratings.

Overall, this project shows the full workflow from web scraping to data cleaning, database storage, and interactive dashboard visualization.

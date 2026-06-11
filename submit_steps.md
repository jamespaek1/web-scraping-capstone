# Submit Steps

Run and verify locally:

```bash
python clean_data.py
python capstone_db_loader.py
streamlit run streamlit_app.py
```

Commit and push:

```bash
git add -A
git commit -m "Complete web scraping capstone project"
git push origin main
```

If using a branch:

```bash
git checkout -b capstone-dashboard
git add -A
git commit -m "Complete web scraping capstone project"
git push origin capstone-dashboard
```

Deploy to Streamlit Community Cloud using:

```text
streamlit_app.py
```

Then paste the deployed URL into:

```text
service_urls.txt
```

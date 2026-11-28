# Datheon Python Tasks (Task 1 + Task 2)

This repository contains two beginner-level Python projects based on the Datheon task descriptions.

## Task 1 — Autonomous Web Scraper & Data Extractor

**Goal:** Scrape paginated product listing pages, parse HTML with BeautifulSoup4, and export structured CSV and JSON.

- Uses `requests` and `BeautifulSoup4`
- Follows the website's pagination link (`li.next a`)
- Extracts title, price, availability, rating, product URL, image URL, and source page
- Includes request timeout/error handling, a user-agent header, and a small delay
- Demo target: [Books to Scrape](https://books.toscrape.com/), a practice website

### Run Task 1

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python task1_scraper.py --pages 10
```

The practice site displays 20 items per page; 10 pages should collect up to 200 records, exceeding the task's 100-record requirement when the site is reachable.

Output:
- `outputs/books.csv`
- `outputs/books.json`

You can set a smaller/larger page count, for example:

```bash
python task1_scraper.py --pages 6 --csv outputs/listings.csv --json outputs/listings.json
```

**Responsible scraping:** Check the site's current terms and robots policy, use reasonable delays, and do not scrape login-protected or private information. This educational script is for the named practice site; adapt it only to sites you are permitted to access.

## Task 2 — Automated Data Cleaning & Schema Transformation

**Goal:** Use Pandas to clean a messy CSV, standardize price/date values, remove duplicates, handle missing values, and produce a schema/quality report.

### Run Task 2

```bash
pip install -r requirements.txt
python task2_cleaner.py --input data/messy_products.csv
```

Outputs:
- `outputs/clean_products.csv`
- `outputs/validation_report.json`

The sample CSV intentionally includes currency symbols, different price formats, missing values, duplicate rows, and an invalid date. The cleaner:
1. Standardizes column names and adds missing schema columns.
2. Trims text and converts blank cells to missing values.
3. Converts price strings to numeric values.
4. Parses dates into `YYYY-MM-DD`.
5. Drops rows without a title and removes duplicate records.
6. Saves the clean CSV and an automated validation report.

## Suggested GitHub upload

Create one public or private repository named `datheon-python-tasks`, then upload all files and folders from this project. Do not upload your virtual environment. The `.gitignore` excludes it and generated outputs.

## Suggested viva explanation

- **Task 1:** “I send an HTTP request to each page, parse its HTML with BeautifulSoup, select each product card, extract the fields, follow the Next link, and export the records as CSV and JSON.”
- **Task 2:** “I load the raw CSV into a Pandas DataFrame, standardize column names, handle missing values, normalize prices and dates, remove duplicates, check the schema, and save both the clean dataset and a JSON quality report.”

"""
Task 1: Autonomous Web Scraper & Data Extractor
Demo target: https://books.toscrape.com/ (a website intended for scraping practice)

Usage:
    python task1_scraper.py --pages 10
    python task1_scraper.py --pages 5 --csv outputs/books.csv --json outputs/books.json

The site has 20 books per page. --pages 10 requests up to 200 records.
Always check a site's terms/robots policy and obtain permission before scraping.
"""
import argparse
import csv
import json
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
HEADERS = {
    "User-Agent": "StudentLearningScraper/1.0 (educational project)"
}

def parse_page(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for card in soup.select("article.product_pod"):
        title_el = card.select_one("h3 a")
        price_el = card.select_one(".price_color")
        availability_el = card.select_one(".availability")
        rating_el = card.select_one("p.star-rating")
        image_el = card.select_one("img")

        if not title_el:
            continue

        title = title_el.get("title") or title_el.get_text(" ", strip=True)
        price_text = price_el.get_text(" ", strip=True) if price_el else ""
        price = price_text.replace("£", "").strip()
        product_url = urljoin(page_url, title_el.get("href", ""))
        image_url = urljoin(page_url, image_el.get("src", "")) if image_el else ""

        rating = ""
        if rating_el:
            rating = next(
                (name for name in rating_el.get("class", [])
                 if name in {"One", "Two", "Three", "Four", "Five"}), ""
            )

        records.append({
            "title": title,
            "price_gbp": price,
            "availability": availability_el.get_text(" ", strip=True) if availability_el else "",
            "rating": rating,
            "product_url": product_url,
            "image_url": image_url,
            "source_page": page_url,
        })
    return records, soup

def scrape(max_pages=10, delay=0.5):
    session = requests.Session()
    session.headers.update(HEADERS)
    current_url = BASE_URL
    all_records = []
    visited = set()

    for page_number in range(1, max_pages + 1):
        if current_url in visited:
            print(f"Stopping: pagination loop detected at {current_url}")
            break
        visited.add(current_url)

        try:
            response = session.get(current_url, timeout=20)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"Request failed on page {page_number}: {exc}")
            break

        records, soup = parse_page(response.text, response.url)
        if not records:
            print(f"No records found on page {page_number}; stopping.")
            break

        all_records.extend(records)
        print(f"Page {page_number}: extracted {len(records)} records "
              f"(total {len(all_records)})")

        next_link = soup.select_one("li.next a")
        if not next_link:
            break
        current_url = urljoin(response.url, next_link.get("href", ""))
        time.sleep(delay)

    return all_records

def save_records(records, csv_path, json_path):
    Path(csv_path).parent.mkdir(parents=True, exist_ok=True)
    Path(json_path).parent.mkdir(parents=True, exist_ok=True)

    if records:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
            writer.writeheader()
            writer.writerows(records)
    else:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            f.write("")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(records)} records to {csv_path} and {json_path}")

def main():
    parser = argparse.ArgumentParser(description="Paginated Books to Scrape extractor")
    parser.add_argument("--pages", type=int, default=10, help="Maximum pages to visit")
    parser.add_argument("--delay", type=float, default=0.5, help="Delay between pages")
    parser.add_argument("--csv", default="outputs/books.csv")
    parser.add_argument("--json", default="outputs/books.json")
    args = parser.parse_args()

    if args.pages < 1:
        parser.error("--pages must be at least 1")
    records = scrape(args.pages, max(0, args.delay))
    save_records(records, args.csv, args.json)
    if len(records) < 100:
        print(f"Note: only {len(records)} records collected. Increase --pages or check site availability.")
    else:
        print("100+ record goal achieved.")

if __name__ == "__main__":
    main()

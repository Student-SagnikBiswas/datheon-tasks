"""
Task 2: Automated Data Cleaning & Schema Transformation

Input CSV expected to have columns:
title, price, date, category, url
The script is tolerant of missing optional columns, but creates a report
and validates required columns after normalization.

Usage:
    python task2_cleaner.py --input data/messy_products.csv
"""
import argparse
import json
import re
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["title", "price", "date", "category", "url"]

def normalize_price(value):
    if pd.isna(value):
        return pd.NA
    s = str(value).strip()
    # Strip currency symbols/codes and thousands separators; retain decimal point.
    s = re.sub(r"[^\d.,\-]", "", s)
    if not s:
        return pd.NA
    # Treat comma as decimal only when it is the final separator with 1-2 digits.
    if "," in s and "." not in s:
        if re.search(r",\d{1,2}$", s):
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    else:
        s = s.replace(",", "")
    try:
        return round(float(s), 2)
    except ValueError:
        return pd.NA

def clean_dataset(input_path, output_path, report_path):
    df = pd.read_csv(input_path, dtype="string")
    original_rows = len(df)
    original_columns = list(df.columns)

    # Standardize column names and add missing schema columns.
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    # Trim text fields and standardize empty strings to missing values.
    for col in df.select_dtypes(include=["string", "object"]).columns:
        df[col] = df[col].str.strip()
        df[col] = df[col].replace("", pd.NA)

    missing_before = {col: int(df[col].isna().sum()) for col in REQUIRED_COLUMNS}

    # Title is essential: drop rows without it. Other missing values are filled
    # with explicit labels so the resulting table remains readable.
    df = df.dropna(subset=["title"])
    df["category"] = df["category"].fillna("Unknown")
    df["url"] = df["url"].fillna("Not provided")

    df["price"] = df["price"].apply(normalize_price).astype("Float64")
    def parse_date(value):
        if pd.isna(value):
            return pd.NaT
        return pd.to_datetime(str(value).strip(), errors="coerce", dayfirst=False)

    parsed_dates = df["date"].apply(parse_date)
    df["date"] = parsed_dates.dt.strftime("%Y-%m-%d").astype("string")

    # Deduplicate by URL when available, otherwise by title.
    before_dedup = len(df)
    df["_dedupe_key"] = df["url"].where(
        df["url"].notna() & (df["url"] != "Not provided"), df["title"].str.lower()
    )
    df = df.drop_duplicates(subset=["_dedupe_key"], keep="first").drop(columns="_dedupe_key")
    duplicates_removed = before_dedup - len(df)

    # Schema validation / quality log.
    invalid_price_count = int(df["price"].isna().sum())
    invalid_date_count = int(df["date"].isna().sum())
    schema_checks = {
        "required_columns_present": all(c in df.columns for c in REQUIRED_COLUMNS),
        "title_non_null": bool(df["title"].notna().all()),
        "price_numeric_or_null": bool(
            df["price"].isna().all() or pd.api.types.is_numeric_dtype(df["price"].dtype)
        ),
        "duplicate_keys_removed": duplicates_removed,
    }

    # Keep required columns first and preserve any metadata columns afterward.
    ordered = REQUIRED_COLUMNS + [c for c in df.columns if c not in REQUIRED_COLUMNS]
    df = df[ordered]

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8")
    report = {
        "input_file": str(input_path),
        "output_file": str(output_path),
        "rows_before": original_rows,
        "rows_after": len(df),
        "rows_dropped_missing_title": original_rows - before_dedup,
        "duplicate_rows_removed": duplicates_removed,
        "missing_required_values_before_cleaning": missing_before,
        "invalid_or_missing_prices_after_cleaning": invalid_price_count,
        "invalid_or_missing_dates_after_cleaning": invalid_date_count,
        "input_columns": original_columns,
        "output_columns": list(df.columns),
        "schema_validation": schema_checks,
    }
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    print(df.head(10).to_string(index=False))
    print(f"\nClean dataset saved: {output_path}")
    print(f"Validation report saved: {report_path}")
    print(f"Rows: {original_rows} -> {len(df)}")

def main():
    parser = argparse.ArgumentParser(description="Clean and validate a CSV dataset")
    parser.add_argument("--input", default="data/messy_products.csv")
    parser.add_argument("--output", default="outputs/clean_products.csv")
    parser.add_argument("--report", default="outputs/validation_report.json")
    args = parser.parse_args()
    clean_dataset(args.input, args.output, args.report)

if __name__ == "__main__":
    main()

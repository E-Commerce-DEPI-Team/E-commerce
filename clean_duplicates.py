
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
STAGING_DIR = Path("data/staging")

STAGING_DIR.mkdir(parents=True, exist_ok=True)


def find_csv(filename):
    matches = list(RAW_DIR.rglob(filename))

    if not matches:
        raise FileNotFoundError(filename)

    return matches[0]


print("=== DATA CLEANING PIPELINE ===")


# --------------------------------
# 1. ORDER REVIEWS AUDIT
# --------------------------------

reviews = pd.read_csv(
    find_csv("olist_order_reviews_dataset.csv")
)

print("\n--- REVIEWS AUDIT ---")

print("Total rows:", len(reviews))

print(
    "Duplicate review_id:",
    reviews.duplicated("review_id").sum()
)

print(
    "Duplicate order_id:",
    reviews.duplicated("order_id").sum()
)

print(
    "Duplicate review_id + order_id:",
    reviews.duplicated(
        ["review_id", "order_id"]
    ).sum()
)

# Preserve all review records
reviews.to_csv(
    STAGING_DIR / "order_reviews_audited.csv",
    index=False
)


# --------------------------------
# 2. GEOLOCATION CLEANING
# --------------------------------

geo = pd.read_csv(
    find_csv("olist_geolocation_dataset.csv")
)

print("\n--- GEOLOCATION CLEANING ---")

raw_rows = len(geo)

clean_geo = geo.drop_duplicates().copy()

clean_rows = len(clean_geo)

removed_rows = raw_rows - clean_rows

print("Original rows:", raw_rows)
print("Clean rows:", clean_rows)
print("Removed exact duplicates:", removed_rows)

# Save cleaned data to the official staging file
clean_geo.to_csv(
    STAGING_DIR / "olist_geolocation_staging.csv",
    index=False
)

# Also keep a separate audit copy
clean_geo.to_csv(
    STAGING_DIR / "geolocation_clean.csv",
    index=False
)


# --------------------------------
# 3. FINAL REPORT
# --------------------------------

report = pd.DataFrame([
    {
        "table": "order_reviews",
        "raw_rows": len(reviews),
        "staging_rows": len(reviews),
        "removed_rows": 0,
        "action": "Preserved for investigation"
    },
    {
        "table": "olist_geolocation_staging",
        "raw_rows": raw_rows,
        "staging_rows": clean_rows,
        "removed_rows": removed_rows,
        "action": "Exact duplicates removed"
    }
])

report.to_csv(
    STAGING_DIR / "duplicate_cleaning_report.csv",
    index=False
)

print("\n--- FINAL REPORT ---")
print(report.to_string(index=False))

print("\n=== CLEANING COMPLETED ===")

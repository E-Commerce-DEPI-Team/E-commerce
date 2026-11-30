
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")

def find_csv(filename):
    matches = list(RAW_DIR.rglob(filename))
    if not matches:
        raise FileNotFoundError(filename)
    return matches[0]


print("=== DEEP DUPLICATE INVESTIGATION ===")

# ORDER REVIEWS
reviews = pd.read_csv(
    find_csv("olist_order_reviews_dataset.csv")
)

print("\n1. ORDER REVIEWS ANALYSIS")

duplicate_reviews = reviews[
    reviews.duplicated("review_id", keep=False)
].copy()

groups = duplicate_reviews.groupby("review_id").agg(
    rows=("review_id", "size"),
    unique_orders=("order_id", "nunique"),
    unique_scores=("review_score", "nunique"),
    unique_messages=("review_comment_message", "nunique"),
    unique_dates=("review_creation_date", "nunique")
)

print("Duplicate review groups:", len(groups))
print("Rows involved:", len(duplicate_reviews))
print("Extra rows beyond first occurrence:",
      duplicate_reviews.duplicated("review_id").sum())

print("\nDuplicate group statistics:")
print(groups.describe())

print("\nGroups with multiple orders:")
print(groups[groups["unique_orders"] > 1].head(15))

print("\nGroups with different scores:")
print(groups[groups["unique_scores"] > 1].head(15))

print("\nSample duplicate records:")
print(duplicate_reviews.head(15).to_string(index=False))


# GEOLOCATION
geo = pd.read_csv(
    find_csv("olist_geolocation_dataset.csv")
)

print("\n2. GEOLOCATION ANALYSIS")

zip_col = "geolocation_zip_code_prefix"

print("Total rows:", len(geo))
print("Exact duplicate rows:", geo.duplicated().sum())
print("Unique ZIP codes:", geo[zip_col].nunique())

zip_analysis = geo.groupby(zip_col).agg(
    rows=(zip_col, "size"),
    unique_coordinates=("geolocation_lat", "nunique"),
    unique_cities=("geolocation_city", "nunique")
)

print("\nZIP code statistics:")
print(zip_analysis.describe())

print("\nZIP codes with multiple coordinates:")
print(
    zip_analysis[
        zip_analysis["unique_coordinates"] > 1
    ].head(15)
)

print("\n=== DEEP INVESTIGATION COMPLETED ===")

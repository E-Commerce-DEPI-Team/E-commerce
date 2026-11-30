
from pathlib import Path

import pandas as pd

BASE = Path("data/staging")

orders = pd.read_csv(BASE / "completeness_order_missing_details.csv")
products = pd.read_csv(BASE / "olist_products_staging.csv")

print("=" * 65)
print("COMPLETENESS FINDINGS REVIEW")
print("=" * 65)

# 1. Unique delivered orders affected
unexpected = orders[
    orders["classification"] == "UNEXPECTED_MISSING_REVIEW"
]

print("\n1. DELIVERED ORDERS")
print("Missing date occurrences:", len(unexpected))
print("Unique affected order IDs:", unexpected["order_id"].nunique())

print("\nMissing columns:")
print(unexpected["missing_column"].value_counts().to_string())

print("\nOrders missing more than one date:")
print(
    unexpected.groupby("order_id")["missing_column"]
    .count()
    .loc[lambda x: x > 1]
    .to_string()
)

# 2. Product missing patterns
columns = [
    "product_category_name",
    "product_name_lenght",
    "product_description_lenght",
    "product_photos_qty",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm",
    "product_category_name_english"
]

missing_products = products[products[columns].isna().any(axis=1)].copy()

missing_products["missing_pattern"] = missing_products[columns].apply(
    lambda row: " + ".join(row.index[row.isna()]),
    axis=1
)

print("\n2. PRODUCT MISSING PATTERNS")
print("Unique affected products:", len(missing_products))

print(
    missing_products["missing_pattern"]
    .value_counts()
    .to_string()
)

print("\n3. PRODUCT CATEGORY COVERAGE")
print("Missing original category:", products["product_category_name"].isna().sum())
print("Missing English translation:", products["product_category_name_english"].isna().sum())

print("\nREVIEW COMPLETED")

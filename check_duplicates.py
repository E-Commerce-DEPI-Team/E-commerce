
from pathlib import Path

import pandas as pd

STAGING_DIR = Path("data/staging")

TABLE_KEYS = {
    "customers": ["customer_id"],
    "orders": ["order_id"],
    "order_items": ["order_id", "order_item_id"],
    "order_payments": ["order_id", "payment_sequential"],
    "order_reviews": ["review_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "category_translation": ["product_category_name"],
}

print("=== DUPLICATE DATA QUALITY REPORT ===")

for table, keys in TABLE_KEYS.items():

    file_path = STAGING_DIR / f"olist_{table}_staging.csv"

    df = pd.read_csv(file_path)

    # Count duplicate primary/composite keys
    duplicate_key_rows = df.duplicated(
        subset=keys, keep=False
    ).sum()

    # Count exact duplicate rows
    exact_duplicates = df.duplicated().sum()

    print(f"\nTable: {table}")
    print(f"Total Rows: {len(df)}")
    print(f"Duplicate Key Rows: {duplicate_key_rows}")
    print(f"Exact Duplicate Rows: {exact_duplicates}")

# Geolocation has no simple unique key.
# ZIP codes are expected to repeat.
geo_path = STAGING_DIR / "olist_geolocation_staging.csv"
geo = pd.read_csv(geo_path)

print("\nTable: geolocation")
print(f"Total Rows: {len(geo)}")
print(
    "Repeated ZIP Code Rows:",
    geo.duplicated(
        subset=["geolocation_zip_code_prefix"],
        keep=False
    ).sum()
)
print("Exact Duplicate Rows:", geo.duplicated().sum())

print("\n=== DUPLICATE CHECK COMPLETED ===")

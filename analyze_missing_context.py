
from pathlib import Path

import pandas as pd

BASE = Path("data/staging")

print("=" * 70)
print("MISSING VALUES CONTEXT ANALYSIS")
print("=" * 70)

# 1. Orders: Missing dates by order status
orders = pd.read_csv(BASE / "olist_orders_staging.csv")

date_columns = [
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date"
]

print("\n1. ORDERS - MISSING DATES BY STATUS")

for column in date_columns:
    print(f"\nMissing: {column}")

    result = (
        orders.assign(is_missing=orders[column].isna())
        .groupby(["order_status", "is_missing"])
        .size()
        .unstack(fill_value=0)
    )

    print(result)

# 2. Products: Missing patterns
products = pd.read_csv(BASE / "olist_products_staging.csv")

product_columns = [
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

print("\n\n2. PRODUCTS - MISSING PATTERNS")

products["missing_original_attributes"] = (
    products[product_columns[:8]].isna().any(axis=1)
)

products["missing_translation"] = (
    products["product_category_name_english"].isna()
)

print(
    products.groupby(
        ["missing_original_attributes", "missing_translation"]
    ).size()
)

print("\nMissing original attributes:")
print(products["missing_original_attributes"].sum())

print("\nMissing English translation:")
print(products["missing_translation"].sum())

# 3. Reviews: Comment patterns
reviews = pd.read_csv(BASE / "olist_order_reviews_staging.csv")

title_missing = reviews["review_comment_title"].isna()
message_missing = reviews["review_comment_message"].isna()

print("\n\n3. REVIEWS - COMMENT PATTERNS")

print("Total reviews:", len(reviews))
print("Title missing:", title_missing.sum())
print("Message missing:", message_missing.sum())
print("Both missing:", (title_missing & message_missing).sum())
print("Title only missing:", (title_missing & ~message_missing).sum())
print("Message only missing:", (~title_missing & message_missing).sum())
print("Both available:", (~title_missing & ~message_missing).sum())

print("\nMISSING CONTEXT ANALYSIS COMPLETED")

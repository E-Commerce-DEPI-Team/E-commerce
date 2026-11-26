
from pathlib import Path

import pandas as pd
import pytest


STAGING_DIR = Path("data/staging")


# Columns that must never contain NULL values
REQUIRED_COLUMNS = {
    "customers": [
        "customer_id",
        "customer_unique_id",
    ],
    "orders": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
    ],
    "order_items": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
    ],
    "order_payments": [
        "order_id",
        "payment_sequential",
        "payment_type",
    ],
    "order_reviews": [
        "review_id",
        "order_id",
        "review_score",
    ],
    "products": [
        "product_id",
    ],
    "sellers": [
        "seller_id",
    ],
    "geolocation": [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
    ],
    "category_translation": [
        "product_category_name",
        "product_category_name_english",
    ],
}


@pytest.mark.parametrize(
    "table,required_columns",
    REQUIRED_COLUMNS.items()
)
def test_required_columns_have_no_missing_values(
    table,
    required_columns
):
    """Required columns must not contain NULL values."""

    file_path = STAGING_DIR / f"olist_{table}_staging.csv"

    df = pd.read_csv(file_path)

    for column in required_columns:
        assert column in df.columns, (
            f"{table}: Missing column {column}"
        )

        missing_count = df[column].isna().sum()

        assert missing_count == 0, (
            f"{table}.{column} contains "
            f"{missing_count} missing values"
        )

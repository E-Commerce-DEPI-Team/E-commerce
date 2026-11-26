from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent

TABLE_FILES = [
    ("customers", "olist_customers_dataset.csv", "olist_customers_staging.csv"),
    ("geolocation", "olist_geolocation_dataset.csv", "olist_geolocation_staging.csv"),
    ("orders", "olist_orders_dataset.csv", "olist_orders_staging.csv"),
    ("order_items", "olist_order_items_dataset.csv", "olist_order_items_staging.csv"),
    ("order_payments", "olist_order_payments_dataset.csv", "olist_order_payments_staging.csv"),
    ("order_reviews", "olist_order_reviews_dataset.csv", "olist_order_reviews_staging.csv"),
    ("products", "olist_products_dataset.csv", "olist_products_staging.csv"),
    ("sellers", "olist_sellers_dataset.csv", "olist_sellers_staging.csv"),
    ("category_translation", "product_category_name_translation.csv", "olist_category_translation_staging.csv"),
]


@pytest.mark.parametrize(
    "table_name, raw_file, staging_file",
    TABLE_FILES,
)
def test_staging_row_count_matches_raw(table_name, raw_file, staging_file):
    """Validate row preservation or documented deduplication."""

    raw_path = PROJECT_ROOT / "data" / "raw" / raw_file
    staging_path = PROJECT_ROOT / "data" / "staging" / staging_file

    assert raw_path.exists(), f"Raw file not found: {raw_path}"
    assert staging_path.exists(), f"Staging file not found: {staging_path}"

    raw_df = pd.read_csv(raw_path)
    staging_df = pd.read_csv(staging_path)

    if table_name == "geolocation":
        expected_df = raw_df.drop_duplicates().reset_index(drop=True)
        actual_df = staging_df.reset_index(drop=True)

        pd.testing.assert_frame_equal(
            actual_df,
            expected_df,
            check_dtype=True,
        )
    else:
        assert len(staging_df) == len(raw_df), (
            f"{table_name}: Raw has {len(raw_df)} rows, "
            f"but Staging has {len(staging_df)} rows"
        )

from pathlib import Path

import pandas as pd


def test_category_translation_quality():
    file_path = Path("data/staging/olist_category_translation_staging.csv")
    df = pd.read_csv(file_path)

    # Check required columns
    assert "product_category_name" in df.columns
    assert "product_category_name_english" in df.columns

    # Check missing values
    assert df["product_category_name"].notna().all()
    assert df["product_category_name_english"].notna().all()

    # Check duplicate Portuguese categories
    assert df["product_category_name"].is_unique

from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/staging")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TABLES = [
    "customers",
    "orders",
    "order_items",
    "order_payments",
    "order_reviews",
    "products",
    "sellers",
    "geolocation",
]

NUMERIC_COLUMNS = {
    "order_items": ["order_item_id", "price", "freight_value"],
    "order_payments": ["payment_sequential", "payment_installments", "payment_value"],
    "order_reviews": ["review_score"],
    "products": [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
    "geolocation": [
        "geolocation_lat",
        "geolocation_lng",
    ],
}

DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_reviews": [
        "review_creation_date",
        "review_answer_timestamp",
    ],
}

ZIP_COLUMNS = {
    "customers": ["customer_zip_code_prefix"],
    "sellers": ["seller_zip_code_prefix"],
    "geolocation": ["geolocation_zip_code_prefix"],
}

report = []


def load_table(name):
    files = list(RAW_DIR.rglob(f"olist_{name}_dataset.csv"))

    if not files:
        raise FileNotFoundError(f"Missing table: {name}")

    return pd.read_csv(files[0], dtype="string", low_memory=False)


def add_result(table, column, check, invalid_count, total_rows):
    report.append({
        "table": table,
        "column": column,
        "check": check,
        "invalid_rows": int(invalid_count),
        "total_rows": int(total_rows),
        "status": "PASS" if invalid_count == 0 else "CHECK",
    })


print("=== DATA TYPE VALIDATION ===")

for table in TABLES:
    df = load_table(table)
    print(f"\nChecking: {table} ({len(df)} rows)")

    # Numeric validation
    for column in NUMERIC_COLUMNS.get(table, []):
        if column not in df.columns:
            continue

        original = df[column]
        converted = pd.to_numeric(original, errors="coerce")

        invalid = original.notna() & converted.isna()

        add_result(
            table, column, "numeric",
            invalid.sum(), len(df)
        )

    # Date validation
    for column in DATE_COLUMNS.get(table, []):
        if column not in df.columns:
            continue

        original = df[column]

        # Skip this column if it is not actually a date field

        converted = pd.to_datetime(
            original,
            errors="coerce",
            format="mixed"
        )

        invalid = original.notna() & converted.isna()

        add_result(
            table, column, "datetime",
            invalid.sum(), len(df)
        )

    # ZIP code validation
    for column in ZIP_COLUMNS.get(table, []):
        if column not in df.columns:
            continue

        values = df[column].str.strip()

        invalid = (
            values.isna()
            | ~values.str.fullmatch(r"\d{5}", na=False)
        )

        add_result(
            table, column, "5_digit_zip_code",
            invalid.sum(), len(df)
        )

    # Review score range
    if table == "order_reviews":
        scores = pd.to_numeric(
            df["review_score"], errors="coerce"
        )

        invalid = (
            scores.notna()
            & ~scores.between(1, 5)
        )

        add_result(
            table, "review_score", "range_1_to_5",
            invalid.sum(), len(df)
        )

    # Geographic coordinate validation
    if table == "geolocation":
        lat = pd.to_numeric(
            df["geolocation_lat"], errors="coerce"
        )
        lng = pd.to_numeric(
            df["geolocation_lng"], errors="coerce"
        )

        invalid_lat = lat.notna() & ~lat.between(-90, 90)
        invalid_lng = lng.notna() & ~lng.between(-180, 180)

        add_result(
            table, "geolocation_lat", "latitude_range",
            invalid_lat.sum(), len(df)
        )

        add_result(
            table, "geolocation_lng", "longitude_range",
            invalid_lng.sum(), len(df)
        )


result = pd.DataFrame(report)

print("\n=== VALIDATION SUMMARY ===")
print(result.to_string(index=False))

output_file = OUTPUT_DIR / "data_type_validation_report.csv"
result.to_csv(output_file, index=False)

print(f"\nReport saved: {output_file}")
print("=== VALIDATION COMPLETED ===")

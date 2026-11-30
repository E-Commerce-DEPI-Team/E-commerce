
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/staging")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

report = []
exceptions = []


def load_table(name):
    files = list(RAW_DIR.rglob(f"olist_{name}_dataset.csv"))

    if not files:
        raise FileNotFoundError(f"Missing table: {name}")

    return pd.read_csv(files[0], low_memory=False)


def add_check(table, rule, invalid_mask, df):
    invalid_mask = invalid_mask.fillna(False)
    invalid_count = int(invalid_mask.sum())

    report.append({
        "table": table,
        "rule": rule,
        "total_rows": len(df),
        "invalid_rows": invalid_count,
        "status": "PASS" if invalid_count == 0 else "CHECK"
    })

    if invalid_count > 0:
        sample = df.loc[invalid_mask].copy()
        sample.insert(0, "source_table", table)
        sample.insert(1, "failed_rule", rule)
        exceptions.append(sample)


def numeric(df, column):
    return pd.to_numeric(df[column], errors="coerce")


def dates(df, column):
    return pd.to_datetime(
        df[column],
        errors="coerce",
        format="mixed"
    )


print("=== BUSINESS RULES VALIDATION ===")


# 1. ORDER ITEMS
df = load_table("order_items")
print("\nChecking order_items...")

for column in ["price", "freight_value"]:
    values = numeric(df, column)

    add_check(
        "order_items",
        f"{column}_non_negative",
        values.notna() & (values < 0),
        df
    )

item_id = numeric(df, "order_item_id")

add_check(
    "order_items",
    "order_item_id_positive_integer",
    item_id.notna() & (
        (item_id < 1) | (item_id % 1 != 0)
    ),
    df
)


# 2. ORDER PAYMENTS
df = load_table("order_payments")
print("Checking order_payments...")

payment_value = numeric(df, "payment_value")

add_check(
    "order_payments",
    "payment_value_non_negative",
    payment_value.notna() & (payment_value < 0),
    df
)

installments = numeric(df, "payment_installments")

add_check(
    "order_payments",
    "payment_installments_non_negative_integer",
    installments.notna() & (
        (installments < 0) | (installments % 1 != 0)
    ),
    df
)

sequential = numeric(df, "payment_sequential")

add_check(
    "order_payments",
    "payment_sequential_positive_integer",
    sequential.notna() & (
        (sequential < 1) | (sequential % 1 != 0)
    ),
    df
)


# 3. PRODUCTS
df = load_table("products")
print("Checking products...")

product_columns = [
    "product_name_lenght",
    "product_description_lenght",
    "product_photos_qty",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm",
]

for column in product_columns:
    values = numeric(df, column)

    add_check(
        "products",
        f"{column}_non_negative",
        values.notna() & (values < 0),
        df
    )


# 4. ORDERS DATE LOGIC
df = load_table("orders")
print("Checking orders...")

purchase = dates(df, "order_purchase_timestamp")
approved = dates(df, "order_approved_at")
carrier = dates(df, "order_delivered_carrier_date")
delivered = dates(df, "order_delivered_customer_date")

add_check(
    "orders",
    "approved_not_before_purchase",
    purchase.notna() & approved.notna() & (approved < purchase),
    df
)

add_check(
    "orders",
    "carrier_not_before_purchase",
    purchase.notna() & carrier.notna() & (carrier < purchase),
    df
)

add_check(
    "orders",
    "delivered_not_before_purchase",
    purchase.notna() & delivered.notna() & (delivered < purchase),
    df
)

add_check(
    "orders",
    "delivered_not_before_carrier",
    carrier.notna() & delivered.notna() & (delivered < carrier),
    df
)


# 5. ORDER REVIEWS DATE LOGIC
df = load_table("order_reviews")
print("Checking order_reviews...")

creation = dates(df, "review_creation_date")
answer = dates(df, "review_answer_timestamp")

add_check(
    "order_reviews",
    "answer_not_before_creation",
    creation.notna() & answer.notna() & (answer < creation),
    df
)


# SAVE REPORTS
result = pd.DataFrame(report)

print("\n=== BUSINESS RULES SUMMARY ===")
print(result.to_string(index=False))

report_path = OUTPUT_DIR / "business_rules_report.csv"
result.to_csv(report_path, index=False)

if exceptions:
    exception_df = pd.concat(exceptions, ignore_index=True, sort=False)
else:
    exception_df = pd.DataFrame()

exception_path = OUTPUT_DIR / "business_rules_exceptions.csv"
exception_df.to_csv(exception_path, index=False)

print("\nReports saved:")
print(report_path)
print(exception_path)

print("\n=== VALIDATION COMPLETED ===")

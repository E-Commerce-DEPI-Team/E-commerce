
from pathlib import Path

import pandas as pd

BASE = Path("data/staging")

def load_csv(filename):
    path = BASE / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    return pd.read_csv(path)


print("=" * 75)
print("DATA COMPLETENESS ASSESSMENT")
print("=" * 75)

# Load source reports and staging datasets
missing_report = load_csv("missing_values_analysis.csv")
orders = load_csv("olist_orders_staging.csv")
reviews = load_csv("olist_order_reviews_staging.csv")
products = load_csv("olist_products_staging.csv")

summary_rows = []
order_details = []
product_details = []


def add_summary(table, column, classification, count, note):
    if count > 0:
        summary_rows.append({
            "table": table,
            "column": column,
            "classification": classification,
            "missing_rows": int(count),
            "note": note
        })


# =========================================================
# 1. REVIEW COMMENTS: OPTIONAL FIELDS
# =========================================================

review_optional_columns = [
    "review_comment_title",
    "review_comment_message"
]

for column in review_optional_columns:
    count = int(reviews[column].isna().sum())

    add_summary(
        "order_reviews",
        column,
        "OPTIONAL_MISSING",
        count,
        "Customer review text is optional; missing comments are not automatic errors"
    )


# =========================================================
# 2. ORDER DATES: STATUS-BASED CLASSIFICATION
# =========================================================

date_rules = {
    "order_approved_at": {
        "expected_statuses": ["canceled", "created"],
        "note": "Approval date may be absent depending on order lifecycle"
    },
    "order_delivered_carrier_date": {
        "expected_statuses": [
            "approved", "canceled", "created",
            "invoiced", "processing", "unavailable"
        ],
        "note": "Carrier handoff date depends on whether the order reached shipping"
    },
    "order_delivered_customer_date": {
        "expected_statuses": [
            "approved", "canceled", "created",
            "invoiced", "processing", "shipped", "unavailable"
        ],
        "note": "Customer delivery date is generally absent before delivery"
    }
}

for column, rule in date_rules.items():

    missing_mask = orders[column].isna()

    for status, group in orders.loc[missing_mask].groupby("order_status"):

        count = len(group)

        if status in rule["expected_statuses"]:
            classification = "STATUS_DEPENDENT_MISSING"
            note = rule["note"]
        elif status == "delivered":
            classification = "UNEXPECTED_MISSING_REVIEW"
            note = "Order is marked delivered but this date is missing"
        else:
            classification = "PENDING_REVIEW"
            note = "Status/date combination requires business investigation"

        add_summary(
            "orders",
            column,
            classification,
            count,
            note
        )

        for _, row in group.iterrows():
            order_details.append({
                "order_id": row["order_id"],
                "order_status": status,
                "missing_column": column,
                "classification": classification,
                "order_purchase_timestamp": row.get(
                    "order_purchase_timestamp"
                )
            })


# =========================================================
# 3. PRODUCT DETAILS: PENDING BUSINESS REVIEW
# =========================================================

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

for column in product_columns:
    count = int(products[column].isna().sum())

    add_summary(
        "products",
        column,
        "PENDING_REVIEW",
        count,
        "Product attribute missing; business requirements must determine whether it is mandatory"
    )


# Product-level detail: one row per product with missing attributes
for _, row in products[products[product_columns].isna().any(axis=1)].iterrows():

    missing_columns = [
        column for column in product_columns
        if pd.isna(row[column])
    ]

    product_details.append({
        "product_id": row["product_id"],
        "missing_attribute_count": len(missing_columns),
        "missing_attributes": "; ".join(missing_columns),
        "classification": "PENDING_REVIEW"
    })


# =========================================================
# 4. BUILD REPORTS
# =========================================================

summary = pd.DataFrame(summary_rows)
order_detail_report = pd.DataFrame(order_details)
product_detail_report = pd.DataFrame(product_details)

summary.to_csv(
    BASE / "completeness_assessment_report.csv",
    index=False
)

order_detail_report.to_csv(
    BASE / "completeness_order_missing_details.csv",
    index=False
)

product_detail_report.to_csv(
    BASE / "completeness_product_missing_details.csv",
    index=False
)


# =========================================================
# 5. DISPLAY RESULTS
# =========================================================

print("\n1. COMPLETENESS CLASSIFICATION SUMMARY")

if summary.empty:
    print("No missing values found.")
else:
    print(
        summary.groupby("classification")["missing_rows"]
        .sum()
        .sort_values(ascending=False)
        .to_string()
    )

print("\n2. DETAILS BY TABLE AND COLUMN")
if not summary.empty:
    print(summary.to_string(index=False))

print("\n3. DELIVERED ORDERS WITH MISSING DATES")

if not order_detail_report.empty:
    delivered_issues = order_detail_report[
        order_detail_report["classification"]
        == "UNEXPECTED_MISSING_REVIEW"
    ]

    print(f"Records requiring review: {len(delivered_issues)}")
    print(
        delivered_issues.groupby("missing_column")
        .size()
        .to_string()
    )
else:
    print("No missing order dates found.")

print("\n4. PRODUCTS WITH MISSING ATTRIBUTES")
print(f"Products requiring review: {len(product_detail_report)}")

print("\nREPORTS SAVED:")
print("data/staging/completeness_assessment_report.csv")
print("data/staging/completeness_order_missing_details.csv")
print("data/staging/completeness_product_missing_details.csv")

print("\nCOMPLETENESS ASSESSMENT COMPLETED")

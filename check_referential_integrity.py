
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")


def load_table(name):
    matches = list(
        RAW_DIR.rglob(f"olist_{name}_dataset.csv")
    )

    if not matches:
        raise FileNotFoundError(name)

    return pd.read_csv(matches[0])


print("=== REFERENTIAL INTEGRITY CHECK ===")

# Load tables
customers = load_table("customers")
orders = load_table("orders")
items = load_table("order_items")
payments = load_table("order_payments")
reviews = load_table("order_reviews")
products = load_table("products")
sellers = load_table("sellers")
geo = load_table("geolocation")

checks = []


def check_fk(child, child_col, parent, parent_col, name):
    child_values = child[child_col].dropna()
    parent_values = set(parent[parent_col].dropna())

    orphan_count = (~child_values.isin(parent_values)).sum()

    null_count = child[child_col].isna().sum()

    checks.append({
        "relationship": name,
        "total_rows": len(child),
        "null_keys": null_count,
        "orphan_keys": orphan_count,
        "status": (
            "PASS"
            if orphan_count == 0 and null_count == 0
            else "CHECK"
        )
    })


# Primary key checks
print("\n--- PRIMARY KEY CHECKS ---")

primary_keys = {
    "customers": (customers, "customer_id"),
    "orders": (orders, "order_id"),
    "products": (products, "product_id"),
    "sellers": (sellers, "seller_id")
}

for name, (df, col) in primary_keys.items():
    duplicates = df[col].duplicated().sum()
    nulls = df[col].isna().sum()

    print(
        f"{name}: duplicates={duplicates}, nulls={nulls}"
    )


# Foreign key checks
print("\n--- FOREIGN KEY CHECKS ---")

check_fk(
    orders, "customer_id",
    customers, "customer_id",
    "orders -> customers"
)

check_fk(
    items, "order_id",
    orders, "order_id",
    "order_items -> orders"
)

check_fk(
    items, "product_id",
    products, "product_id",
    "order_items -> products"
)

check_fk(
    items, "seller_id",
    sellers, "seller_id",
    "order_items -> sellers"
)

check_fk(
    payments, "order_id",
    orders, "order_id",
    "payments -> orders"
)

check_fk(
    reviews, "order_id",
    orders, "order_id",
    "reviews -> orders"
)

# ZIP code coverage checks
check_fk(
    customers, "customer_zip_code_prefix",
    geo, "geolocation_zip_code_prefix",
    "customers -> geolocation"
)

check_fk(
    sellers, "seller_zip_code_prefix",
    geo, "geolocation_zip_code_prefix",
    "sellers -> geolocation"
)


# Final report
report = pd.DataFrame(checks)

print("\n--- FINAL REPORT ---")
print(report.to_string(index=False))

output_dir = Path("data/staging")
output_dir.mkdir(parents=True, exist_ok=True)

report.to_csv(
    output_dir / "referential_integrity_report.csv",
    index=False
)

print("\nReport saved successfully.")
print("=== CHECK COMPLETED ===")

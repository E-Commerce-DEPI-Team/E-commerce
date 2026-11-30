
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/staging")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_table(name):
    files = list(
        RAW_DIR.rglob(f"olist_{name}_dataset.csv")
    )

    if not files:
        raise FileNotFoundError(name)

    return pd.read_csv(files[0])


def normalize_zip(series):
    return (
        series.astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
        .str.zfill(5)
    )


print("=== ZIP CODE CONTEXT ANALYSIS ===")

customers = load_table("customers")
sellers = load_table("sellers")
geo = load_table("geolocation")

geo_codes = set(
    normalize_zip(
        geo["geolocation_zip_code_prefix"]
    ).dropna()
)

# Customer exceptions
customers["normalized_zip"] = normalize_zip(
    customers["customer_zip_code_prefix"]
)

missing_customers = customers[
    ~customers["normalized_zip"].isin(geo_codes)
].copy()

# Seller exceptions
sellers["normalized_zip"] = normalize_zip(
    sellers["seller_zip_code_prefix"]
)

missing_sellers = sellers[
    ~sellers["normalized_zip"].isin(geo_codes)
].copy()


print("\n--- CUSTOMER STATE ANALYSIS ---")

print(
    missing_customers["customer_state"]
    .value_counts()
)

print("\n--- CUSTOMER CITY ANALYSIS ---")

print(
    missing_customers.groupby(
        ["customer_state", "customer_city"]
    ).size().sort_values(ascending=False).head(20)
)

print("\n--- SELLER DETAILS ---")

print(
    missing_sellers[
        [
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state"
        ]
    ].to_string(index=False)
)

print("\n--- ZIP LENGTH ANALYSIS ---")

print(
    "Customer ZIP lengths:",
    customers["normalized_zip"].str.len().value_counts().to_dict()
)

print(
    "Seller ZIP lengths:",
    sellers["normalized_zip"].str.len().value_counts().to_dict()
)

# Save exception details
missing_customers.to_csv(
    OUTPUT_DIR / "customer_zip_exceptions.csv",
    index=False
)

missing_sellers.to_csv(
    OUTPUT_DIR / "seller_zip_exceptions.csv",
    index=False
)

print("\nException reports saved.")
print("=== ANALYSIS COMPLETED ===")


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


print("=== ZIP CODE INVESTIGATION ===")

customers = load_table("customers")
sellers = load_table("sellers")
geo = load_table("geolocation")

# Normalize ZIP codes
geo_zip = normalize_zip(
    geo["geolocation_zip_code_prefix"]
)

customer_zip = normalize_zip(
    customers["customer_zip_code_prefix"]
)

seller_zip = normalize_zip(
    sellers["seller_zip_code_prefix"]
)

geo_codes = set(geo_zip.dropna())

# Find missing customer ZIP codes
missing_customer = customers[
    ~customer_zip.isin(geo_codes)
].copy()

missing_customer["normalized_zip"] = (
    customer_zip[~customer_zip.isin(geo_codes)]
)

# Find missing seller ZIP codes
missing_seller = sellers[
    ~seller_zip.isin(geo_codes)
].copy()

missing_seller["normalized_zip"] = (
    seller_zip[~seller_zip.isin(geo_codes)]
)

print("\n--- CUSTOMER ZIP INVESTIGATION ---")

print("Affected customer rows:", len(missing_customer))

print(
    "Unique missing ZIP codes:",
    missing_customer["normalized_zip"].nunique()
)

print(
    missing_customer["normalized_zip"]
    .value_counts()
    .head(20)
)

print("\n--- SELLER ZIP INVESTIGATION ---")

print("Affected seller rows:", len(missing_seller))

print(
    "Unique missing ZIP codes:",
    missing_seller["normalized_zip"].nunique()
)

print(
    missing_seller["normalized_zip"]
    .value_counts()
)

# Save investigation results
missing_customer.to_csv(
    OUTPUT_DIR / "missing_customer_zip.csv",
    index=False
)

missing_seller.to_csv(
    OUTPUT_DIR / "missing_seller_zip.csv",
    index=False
)

print("\nInvestigation files saved.")
print("=== INVESTIGATION COMPLETED ===")

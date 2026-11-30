
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
STAGING = Path("data/staging")

RAW_CUSTOMERS = RAW / "olist_customers_dataset.csv"
STAGING_CUSTOMERS = STAGING / "olist_customers_staging.csv"

RAW_GEO = RAW / "olist_geolocation_dataset.csv"
STAGING_GEO = STAGING / "olist_geolocation_staging.csv"

OUTPUT = STAGING / "customer_geolocation_coverage_comparison.csv"


def load_prefixes(path, column):
    df = pd.read_csv(path, dtype={column: "string"})

    return set(
        df[column]
        .dropna()
        .str.strip()
        .str.zfill(5)
        .unique()
    )


def normalize(series):
    return series.astype("string").str.strip().str.zfill(5)


print("=" * 70)
print("CUSTOMER GEOLOCATION COVERAGE COMPARISON")
print("=" * 70)

customers = pd.read_csv(
    STAGING_CUSTOMERS,
    dtype={"customer_zip_code_prefix": "string"}
)

customers["customer_zip_code_prefix"] = normalize(
    customers["customer_zip_code_prefix"]
)

raw_prefixes = load_prefixes(
    RAW_GEO, "geolocation_zip_code_prefix"
)

staging_prefixes = load_prefixes(
    STAGING_GEO, "geolocation_zip_code_prefix"
)

customer_counts = (
    customers.groupby("customer_zip_code_prefix")
    .size()
    .reset_index(name="customer_rows")
)

results = []

for _, row in customer_counts.iterrows():
    zip_code = row["customer_zip_code_prefix"]

    in_raw = zip_code in raw_prefixes
    in_staging = zip_code in staging_prefixes

    if in_raw and in_staging:
        status = "PASS"
    elif in_raw:
        status = "STAGING_MISSING"
    else:
        status = "SOURCE_MISSING"

    results.append({
        "customer_zip_prefix": zip_code,
        "customer_rows": row["customer_rows"],
        "exists_in_raw_geolocation": in_raw,
        "exists_in_staging_geolocation": in_staging,
        "status": status
    })

report = pd.DataFrame(results)

print("\n1. UNIQUE ZIP PREFIX SUMMARY")
print(report["status"].value_counts())

print("\n2. CUSTOMER ROW SUMMARY")
print(
    report.groupby("status")["customer_rows"]
    .sum()
    .to_string()
)

print("\n3. EXCEPTIONS")
exceptions = report[report["status"] != "PASS"]
print(exceptions.to_string(index=False))

report.to_csv(OUTPUT, index=False)

print("\nReport saved:", OUTPUT)
print("\nCUSTOMER GEOLOCATION COMPARISON COMPLETED")

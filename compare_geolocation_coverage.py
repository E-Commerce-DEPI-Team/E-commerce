
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
STAGING_DIR = Path("data/staging")

SELLERS_FILE = STAGING_DIR / "olist_sellers_staging.csv"
RAW_GEO_FILE = RAW_DIR / "olist_geolocation_dataset.csv"
STAGING_GEO_FILE = STAGING_DIR / "olist_geolocation_staging.csv"

OUTPUT_FILE = STAGING_DIR / "geolocation_coverage_comparison.csv"

def load_zip_prefixes(path, column):
    df = pd.read_csv(path, dtype={column: "string"})

    return set(
        df[column]
        .dropna()
        .str.strip()
        .str.zfill(5)
        .unique()
    )

print("=" * 70)
print("RAW VS STAGING GEOLOCATION COVERAGE")
print("=" * 70)

sellers = pd.read_csv(
    SELLERS_FILE,
    dtype={"seller_zip_code_prefix": "string"}
)

sellers["seller_zip_code_prefix"] = (
    sellers["seller_zip_code_prefix"]
    .str.strip()
    .str.zfill(5)
)

raw_prefixes = load_zip_prefixes(
    RAW_GEO_FILE,
    "geolocation_zip_code_prefix"
)

staging_prefixes = load_zip_prefixes(
    STAGING_GEO_FILE,
    "geolocation_zip_code_prefix"
)

results = []

for zip_code in sorted(
    sellers["seller_zip_code_prefix"].dropna().unique()
):
    in_raw = zip_code in raw_prefixes
    in_staging = zip_code in staging_prefixes

    results.append({
        "seller_zip_prefix": zip_code,
        "exists_in_raw_geolocation": in_raw,
        "exists_in_staging_geolocation": in_staging,
        "status": (
            "PASS" if in_raw and in_staging
            else "STAGING_MISSING" if in_raw
            else "SOURCE_MISSING"
        )
    })

report = pd.DataFrame(results)

print("\n1. COVERAGE SUMMARY")
print(report["status"].value_counts())

print("\n2. EXCEPTIONS")
exceptions = report[report["status"] != "PASS"]
print(exceptions.to_string(index=False))

report.to_csv(OUTPUT_FILE, index=False)

print("\nReport saved:", OUTPUT_FILE)
print("\nGEOLOCATION COVERAGE COMPARISON COMPLETED")

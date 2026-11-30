
from pathlib import Path

import pandas as pd

BASE = Path("data/staging")

SELLERS_FILE = BASE / "olist_sellers_staging.csv"
GEO_FILE = BASE / "olist_geolocation_staging.csv"

OUTPUT_FILE = BASE / "orphan_sellers_analysis.csv"

print("=" * 70)
print("SELLERS - GEOLOCATION ORPHAN KEY INVESTIGATION")
print("=" * 70)

# Read ZIP prefixes as strings to preserve leading zeros
sellers = pd.read_csv(
    SELLERS_FILE,
    dtype={"seller_zip_code_prefix": "string"}
)

geo = pd.read_csv(
    GEO_FILE,
    dtype={"geolocation_zip_code_prefix": "string"}
)

# Normalize ZIP prefixes
sellers["seller_zip_code_prefix"] = (
    sellers["seller_zip_code_prefix"]
    .str.strip()
    .str.zfill(5)
)

geo["geolocation_zip_code_prefix"] = (
    geo["geolocation_zip_code_prefix"]
    .str.strip()
    .str.zfill(5)
)

# Get unique geolocation ZIP prefixes
geo_prefixes = set(
    geo["geolocation_zip_code_prefix"].dropna().unique()
)

# Find sellers whose ZIP prefix is absent from geolocation
orphan_mask = (
    sellers["seller_zip_code_prefix"].isna()
    | ~sellers["seller_zip_code_prefix"].isin(geo_prefixes)
)

orphans = sellers[orphan_mask].copy()

print("\n1. SUMMARY")
print("Total sellers:", len(sellers))
print("Unique geolocation ZIP prefixes:", len(geo_prefixes))
print("Orphan seller rows:", len(orphans))
print(
    "Unique orphan ZIP prefixes:",
    orphans["seller_zip_code_prefix"].nunique()
)

print("\n2. ORPHAN SELLERS DETAILS")

if orphans.empty:
    print("No orphan sellers found.")
else:
    print(
        orphans[
            [
                "seller_id",
                "seller_zip_code_prefix",
                "seller_city",
                "seller_state"
            ]
        ].to_string(index=False)
    )

print("\n3. ORPHAN ZIP PREFIX SUMMARY")

print(
    orphans.groupby(
        ["seller_zip_code_prefix", "seller_city", "seller_state"],
        dropna=False
    ).size().reset_index(name="seller_count").to_string(index=False)
)

# Save investigation report
orphans.to_csv(OUTPUT_FILE, index=False)

print("\nReport saved:", OUTPUT_FILE)
print("\nORPHAN KEY INVESTIGATION COMPLETED")

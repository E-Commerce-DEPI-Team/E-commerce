
from pathlib import Path

import pandas as pd

RAW_FILE = Path("data/raw/olist_orders_dataset.csv")
STAGING_FILE = Path("data/staging/olist_orders_staging.csv")
EXCEPTIONS_FILE = Path("data/staging/business_rules_exceptions.csv")

DATE_COLUMNS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

KEY = "order_id"

print("=" * 65)
print("RAW VS STAGING COMPARISON")
print("=" * 65)

# 1. Check files
for file in [RAW_FILE, STAGING_FILE, EXCEPTIONS_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"File not found: {file}")

# 2. Load datasets
raw = pd.read_csv(RAW_FILE)
staging = pd.read_csv(STAGING_FILE)
exceptions = pd.read_csv(EXCEPTIONS_FILE)

print("\n1. ROW COUNTS")
print("Raw rows:", len(raw))
print("Staging rows:", len(staging))

print("\n2. DUPLICATE ORDER IDS")
print("Raw duplicates:", raw[KEY].duplicated().sum())
print("Staging duplicates:", staging[KEY].duplicated().sum())

# 3. Check required columns
required = [KEY] + DATE_COLUMNS

for col in required:
    if col not in raw.columns or col not in staging.columns:
        raise ValueError(f"Missing column in Raw or Staging: {col}")

# 4. Compare order IDs
raw_ids = set(raw[KEY].dropna())
staging_ids = set(staging[KEY].dropna())

print("\n3. ORDER ID COMPARISON")
print("IDs in Raw:", len(raw_ids))
print("IDs in Staging:", len(staging_ids))
print("Missing from Staging:", len(raw_ids - staging_ids))
print("Extra in Staging:", len(staging_ids - raw_ids))

# Stop detailed comparison if keys are not unique
if raw[KEY].duplicated().any() or staging[KEY].duplicated().any():
    raise ValueError(
        "Duplicate order IDs found. Resolve key uniqueness "
        "before one-to-one comparison."
    )

# 5. Merge Raw and Staging
merged = raw[required].merge(
    staging[required],
    on=KEY,
    how="outer",
    suffixes=("_raw", "_staging"),
    indicator=True,
    validate="one_to_one"
)

matched = merged[merged["_merge"] == "both"].copy()

print("\n4. MATCHING RECORDS")
print("Matched orders:", len(matched))
print("Raw only:", (merged["_merge"] == "left_only").sum())
print("Staging only:", (merged["_merge"] == "right_only").sum())

# 6. Compare date columns
print("\n5. DATE COMPARISON")

date_results = []

for col in DATE_COLUMNS:

    raw_dates = pd.to_datetime(
        matched[f"{col}_raw"], errors="coerce"
    )

    staging_dates = pd.to_datetime(
        matched[f"{col}_staging"], errors="coerce"
    )

    equal = (
        raw_dates.eq(staging_dates)
        | (raw_dates.isna() & staging_dates.isna())
    )

    mismatches = int((~equal).sum())

    date_results.append({
        "column": col,
        "matched_rows": len(matched),
        "mismatches": mismatches,
        "status": "PASS" if mismatches == 0 else "CHECK"
    })

date_report = pd.DataFrame(date_results)
print(date_report.to_string(index=False))

# 7. Check the 189 exception orders
print("\n6. EXCEPTION ORDERS COMPARISON")

exception_ids = exceptions[KEY].dropna().unique()

exception_comparison = merged[
    merged[KEY].isin(exception_ids)
].copy()

print("Exception orders:", len(exception_ids))
print("Found in both:", (
    exception_comparison["_merge"] == "both"
).sum())

exception_mismatches = []

for col in DATE_COLUMNS:

    subset = exception_comparison[
        exception_comparison["_merge"] == "both"
    ]

    raw_dates = pd.to_datetime(
        subset[f"{col}_raw"], errors="coerce"
    )

    staging_dates = pd.to_datetime(
        subset[f"{col}_staging"], errors="coerce"
    )

    equal = (
        raw_dates.eq(staging_dates)
        | (raw_dates.isna() & staging_dates.isna())
    )

    exception_mismatches.append({
        "column": col,
        "mismatches": int((~equal).sum())
    })

print(pd.DataFrame(exception_mismatches).to_string(index=False))

# 8. Save report
date_report.to_csv(
    "data/staging/raw_staging_date_comparison.csv",
    index=False
)

print("\nReport saved:")
print("data/staging/raw_staging_date_comparison.csv")

print("\nRAW VS STAGING COMPARISON COMPLETED")

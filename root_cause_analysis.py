
from pathlib import Path

import pandas as pd

print("=" * 65)
print("ROOT CAUSE ANALYSIS")
print("=" * 65)

# Locate original Olist orders dataset
files = list(Path("data/raw").rglob("olist_orders_dataset.csv"))

if not files:
    print("ERROR: Original orders dataset not found!")
    raise SystemExit(1)

raw_file = files[0]

print("\nRaw source:", raw_file)

raw = pd.read_csv(raw_file)
audit = pd.read_csv(
    "data/staging/business_exceptions_audit.csv"
)

# Select important columns
columns = [
    "order_id",
    "order_status",
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date"
]

print("\n1. RAW DATA COMPARISON")

for rule in audit["failed_rule"].unique():

    subset = audit[audit["failed_rule"] == rule]

    print(f"\nRule: {rule}")
    print("Affected orders:", len(subset))

    merged = subset[["order_id"]].merge(
        raw[columns],
        on="order_id",
        how="left",
        suffixes=("_audit", "_raw"),
        indicator=True
    )

    print("Orders found in raw:", (merged["_merge"] == "both").sum())
    print("Orders missing in raw:", (merged["_merge"] == "left_only").sum())

    if rule == "carrier_not_before_purchase":
        date_cols = [
            "order_purchase_timestamp",
            "order_delivered_carrier_date"
        ]
    else:
        date_cols = [
            "order_delivered_carrier_date",
            "order_delivered_customer_date"
        ]

    print("\nRaw date samples:")
    print(merged[columns].head(5).to_string(index=False))

# Check missing delivery date in raw
print("\n2. MISSING DELIVERY DATE CHECK")

missing = audit[
    audit["order_delivered_customer_date"].isna()
]

check = missing[["order_id"]].merge(
    raw[columns],
    on="order_id",
    how="left"
)

print(check.to_string(index=False))

# Save comparison
audit_ids = audit[["order_id", "failed_rule"]]

comparison = audit_ids.merge(
    raw[columns],
    on="order_id",
    how="left"
)

comparison.to_csv(
    "data/staging/root_cause_analysis.csv",
    index=False
)

print("\nReport saved:")
print("data/staging/root_cause_analysis.csv")

print("\nROOT CAUSE ANALYSIS COMPLETED")

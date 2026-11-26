
import pandas as pd

FILE = "data/staging/business_rules_exceptions.csv"

df = pd.read_csv(FILE)

date_cols = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date"
]

for col in date_cols:
    df[col] = pd.to_datetime(df[col], errors="coerce")

print("=" * 65)
print("BUSINESS EXCEPTIONS DEEP AUDIT")
print("=" * 65)

# 1. Unique orders
print("\n1. UNIQUE ORDER ANALYSIS")

print("Total exception records:", len(df))
print("Unique order IDs:", df["order_id"].nunique())

print("\nExceptions per rule:")
print(df.groupby("failed_rule").agg(
    exception_records=("order_id", "size"),
    unique_orders=("order_id", "nunique")
))

# 2. Check overlap
print("\n2. RULE OVERLAP")

overlap = df.groupby("order_id")["failed_rule"].nunique()
print("Orders failing multiple rules:", (overlap > 1).sum())

# 3. Calculate time differences
df["carrier_vs_purchase_minutes"] = (
    df["order_delivered_carrier_date"]
    - df["order_purchase_timestamp"]
).dt.total_seconds() / 60

df["customer_vs_carrier_minutes"] = (
    df["order_delivered_customer_date"]
    - df["order_delivered_carrier_date"]
).dt.total_seconds() / 60

# 4. Extreme carrier cases
print("\n3. MOST EXTREME CARRIER CASES")

carrier = df[
    df["failed_rule"] == "carrier_not_before_purchase"
].sort_values("carrier_vs_purchase_minutes")

cols = [
    "order_id",
    "order_status",
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "carrier_vs_purchase_minutes"
]

print(carrier[cols].head(10).to_string(index=False))

# 5. Delivery cases
print("\n4. DELIVERY EXCEPTIONS")

delivery = df[
    df["failed_rule"] == "delivered_not_before_carrier"
].sort_values("customer_vs_carrier_minutes")

cols = [
    "order_id",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "customer_vs_carrier_minutes"
]

print(delivery[cols].head(10).to_string(index=False))

# 6. Missing delivery dates
print("\n5. MISSING DELIVERY DATES")

missing = df[
    df["order_delivered_customer_date"].isna()
]

print(missing[[
    "order_id",
    "order_status",
    "order_purchase_timestamp",
    "order_delivered_carrier_date"
]].to_string(index=False))

# 7. Save audit
df.to_csv(
    "data/staging/business_exceptions_audit.csv",
    index=False
)

print("\nAudit report saved.")
print("BUSINESS EXCEPTIONS DEEP AUDIT COMPLETED")

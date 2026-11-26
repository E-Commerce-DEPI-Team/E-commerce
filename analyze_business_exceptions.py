
import pandas as pd

INPUT_FILE = "data/staging/business_rules_exceptions.csv"

df = pd.read_csv(INPUT_FILE)

date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for col in date_columns:
    df[col] = pd.to_datetime(df[col], errors="coerce")

print("=" * 60)
print("BUSINESS EXCEPTIONS ANALYSIS")
print("=" * 60)

# 1. Count exceptions
print("\n1. EXCEPTIONS COUNT")
print(df.groupby("failed_rule").size())

# 2. Order status analysis
print("\n2. ORDER STATUS")
print(pd.crosstab(df["failed_rule"], df["order_status"]))

# 3. Analyze time differences
print("\n3. TIME DIFFERENCES")

df["carrier_vs_purchase_minutes"] = (
    df["order_delivered_carrier_date"]
    - df["order_purchase_timestamp"]
).dt.total_seconds() / 60

df["customer_vs_carrier_minutes"] = (
    df["order_delivered_customer_date"]
    - df["order_delivered_carrier_date"]
).dt.total_seconds() / 60

for rule, column in [
    ("carrier_not_before_purchase", "carrier_vs_purchase_minutes"),
    ("delivered_not_before_carrier", "customer_vs_carrier_minutes")
]:
    subset = df[df["failed_rule"] == rule]

    print(f"\nRule: {rule}")
    print(subset[column].describe())

# 4. Missing dates
print("\n4. MISSING DATE VALUES")
print(df[date_columns].isna().sum())

# 5. Save detailed analysis
df.to_csv(
    "data/staging/business_exceptions_analysis.csv",
    index=False
)

print("\nAnalysis saved successfully.")
print("\nBUSINESS EXCEPTIONS ANALYSIS COMPLETED")

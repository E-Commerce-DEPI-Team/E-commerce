
import pandas as pd

INPUT_FILE = "data/staging/business_exceptions_audit.csv"

OUTPUT_FILE = "data/staging/business_exceptions_classified.csv"

df = pd.read_csv(INPUT_FILE)

print("=" * 65)
print("BUSINESS EXCEPTIONS CLASSIFICATION")
print("=" * 65)

# Calculate absolute time differences in hours
df["carrier_difference_hours"] = (
    df["carrier_vs_purchase_minutes"].abs() / 60
)

df["delivery_difference_hours"] = (
    df["customer_vs_carrier_minutes"].abs() / 60
)

def classify_priority(hours):
    if pd.isna(hours):
        return "NOT_APPLICABLE"

    if hours < 2:
        return "MINOR"

    elif hours <= 24:
        return "MAJOR"

    return "CRITICAL"

# Classify each exception
df["priority"] = "NOT_APPLICABLE"

carrier_mask = (
    df["failed_rule"] == "carrier_not_before_purchase"
)

delivery_mask = (
    df["failed_rule"] == "delivered_not_before_carrier"
)

df.loc[carrier_mask, "priority"] = (
    df.loc[carrier_mask, "carrier_difference_hours"]
    .apply(classify_priority)
)

df.loc[delivery_mask, "priority"] = (
    df.loc[delivery_mask, "delivery_difference_hours"]
    .apply(classify_priority)
)

# Add independent missing-date flag
df["missing_delivery_date"] = (
    df["order_delivered_customer_date"].isna()
)

# Identify source-confirmed exceptions
df["source_confirmed"] = True

# Display classification
print("\n1. PRIORITY DISTRIBUTION")

print(
    df.groupby(["failed_rule", "priority"])
    .size()
    .unstack(fill_value=0)
)

print("\n2. MISSING DELIVERY DATE")

print(
    df.groupby(
        ["order_status", "missing_delivery_date"]
    ).size()
)

# Show critical cases
print("\n3. CRITICAL EXCEPTIONS")

critical = df[df["priority"] == "CRITICAL"]

print(
    critical[
        [
            "order_id",
            "failed_rule",
            "order_status",
            "carrier_difference_hours",
            "delivery_difference_hours"
        ]
    ].to_string(index=False)
)

# Save classified data
df.to_csv(OUTPUT_FILE, index=False)

print("\nReport saved:", OUTPUT_FILE)

print("\nBUSINESS EXCEPTIONS CLASSIFICATION COMPLETED")

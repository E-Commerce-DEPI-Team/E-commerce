
from pathlib import Path

import pandas as pd

BASE = Path("data/staging")

orders = pd.read_csv(BASE / "olist_orders_staging.csv")

print("=" * 70)
print("MISSING DATA ANOMALIES INVESTIGATION")
print("=" * 70)

# Delivered orders with missing important dates
delivered = orders[orders["order_status"] == "delivered"]

delivered_anomalies = delivered[
    delivered[
        [
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date"
        ]
    ].isna().any(axis=1)
].copy()

# Canceled orders that have shipping/delivery timestamps
canceled = orders[orders["order_status"] == "canceled"]

canceled_anomalies = canceled[
    canceled[
        [
            "order_delivered_carrier_date",
            "order_delivered_customer_date"
        ]
    ].notna().any(axis=1)
].copy()

print("\n1. DELIVERED ORDERS WITH MISSING DATES")
print("Count:", len(delivered_anomalies))

print(
    delivered_anomalies[
        [
            "order_id",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date"
        ]
    ].to_string(index=False)
)

print("\n2. CANCELED ORDERS WITH SHIPPING/DELIVERY DATES")
print("Count:", len(canceled_anomalies))

print(
    canceled_anomalies[
        [
            "order_id",
            "order_delivered_carrier_date",
            "order_delivered_customer_date"
        ]
    ].to_string(index=False)
)

# Save order anomalies
order_report = pd.concat(
    [
        delivered_anomalies.assign(anomaly_type="delivered_missing_date"),
        canceled_anomalies.assign(anomaly_type="canceled_has_shipping_date")
    ],
    ignore_index=True
)

order_report.to_csv(
    BASE / "missing_dates_anomalies.csv",
    index=False
)

# Products with missing attributes
products = pd.read_csv(BASE / "olist_products_staging.csv")

product_missing = products[
    products.isna().any(axis=1)
].copy()

print("\n3. PRODUCTS WITH MISSING ATTRIBUTES")
print("Count:", len(product_missing))

print("\nMissing values by column:")
print(product_missing.isna().sum())

product_missing.to_csv(
    BASE / "products_missing_details.csv",
    index=False
)

print("\nReports saved:")
print("data/staging/missing_dates_anomalies.csv")
print("data/staging/products_missing_details.csv")

print("\nINVESTIGATION COMPLETED")

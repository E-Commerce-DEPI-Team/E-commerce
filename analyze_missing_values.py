
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data/staging")

FILES = [
    "olist_customers_staging.csv",
    "olist_orders_staging.csv",
    "olist_order_items_staging.csv",
    "olist_order_payments_staging.csv",
    "olist_order_reviews_staging.csv",
    "olist_products_staging.csv",
    "olist_sellers_staging.csv",
]

all_results = []

print("=" * 70)
print("MISSING VALUES ANALYSIS")
print("=" * 70)

for filename in FILES:
    path = DATA_DIR / filename

    if not path.exists():
        print(f"\nFile not found: {filename}")
        continue

    df = pd.read_csv(path)

    missing = df.isna().sum()
    missing = missing[missing > 0]

    print(f"\nTABLE: {filename}")
    print(f"Total rows: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    if missing.empty:
        print("No missing values.")
        continue

    for column, count in missing.items():
        percentage = (count / len(df)) * 100

        print(
            f"{column}: {count} missing "
            f"({percentage:.2f}%)"
        )

        all_results.append({
            "table": filename,
            "column": column,
            "missing_values": count,
            "total_rows": len(df),
            "missing_percentage": round(percentage, 2)
        })

if all_results:
    report = pd.DataFrame(all_results)

    output = DATA_DIR / "missing_values_analysis.csv"
    report.to_csv(output, index=False)

    print("\nReport saved:", output)

print("\nMISSING VALUES ANALYSIS COMPLETED")

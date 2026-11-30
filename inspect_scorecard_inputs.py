
from pathlib import Path

import pandas as pd

BASE = Path("data/staging")

print("=" * 70)
print("SCORECARD INPUT INVESTIGATION")
print("=" * 70)

# 1. Referential Integrity
ref = pd.read_csv(BASE / "referential_integrity_report.csv")

print("\n1. FULL REFERENTIAL INTEGRITY REPORT")
print(ref.to_string(index=False))

print("\n2. FAILED / CHECK RELATIONSHIPS")
print(
    ref[ref["status"] != "PASS"].to_string(index=False)
)

# 2. Structural Integrity
validation = pd.read_csv(BASE / "validation_report.csv")

columns = [
    "missing_key_rows",
    "duplicate_key_rows",
    "exact_duplicate_rows"
]

print("\n3. STRUCTURAL INTEGRITY EXCEPTIONS")

for column in columns:
    values = pd.to_numeric(validation[column], errors="coerce")
    failed = validation[values > 0]

    print(f"\nChecking: {column}")
    if failed.empty:
        print("No exceptions")
    else:
        print(failed[["table", column]].to_string(index=False))

print("\nINVESTIGATION COMPLETED")


from pathlib import Path

import pandas as pd

STAGING = Path("data/staging")

files = sorted(STAGING.glob("olist_*_staging.csv"))

print("=" * 70)
print("STAGING DUPLICATES AUDIT")
print("=" * 70)

results = []

for file in files:
    df = pd.read_csv(file)

    exact_duplicates = int(df.duplicated().sum())

    results.append({
        "table": file.stem,
        "staging_rows": len(df),
        "exact_duplicate_rows": exact_duplicates,
        "status": "PASS" if exact_duplicates == 0 else "CHECK"
    })

report = pd.DataFrame(results)

print("\nSTAGING DUPLICATES SUMMARY")
print(report.to_string(index=False))

report.to_csv(
    STAGING / "staging_duplicates_audit.csv",
    index=False
)

print("\nReport saved:")
print("data/staging/staging_duplicates_audit.csv")

print("\nAUDIT COMPLETED")

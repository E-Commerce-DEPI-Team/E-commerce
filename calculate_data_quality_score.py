
import pandas as pd
from pathlib import Path

BASE = Path("data/staging")


def load_report(filename):
    path = BASE / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing report: {path}")

    return pd.read_csv(path)


def add_score(name, passed, total, note, unresolved=0):
    score = passed / total * 100 if total else None

    score_rows.append({
        "dimension": name,
        "passed_checks": passed,
        "unresolved_checks": unresolved,
        "failed_checks": total - passed - unresolved,
        "total_checks": total,
        "score_percentage": round(score, 2) if score is not None else None,
        "note": note
    })


def add_issue(dimension, item, affected_rows, classification):
    issue_rows.append({
        "dimension": dimension,
        "item": item,
        "affected_rows": int(affected_rows),
        "classification": classification
    })


score_rows = []
coverage_rows = []
issue_rows = []

print("=" * 75)
print("FINAL DATA QUALITY SCORECARD")
print("=" * 75)


# =========================================================
# 1. STRUCTURAL INTEGRITY
# =========================================================

validation = load_report("validation_report.csv")
duplicates = load_report("staging_duplicates_audit.csv")

structural_passed = 0
structural_total = 0

# Missing primary / key values
for _, row in validation.iterrows():
    structural_total += 1

    missing_keys = int(row["missing_key_rows"])

    if missing_keys == 0:
        structural_passed += 1
    else:
        add_issue(
            "Structural Integrity",
            f'{row["table"]}: missing key rows',
            missing_keys,
            "FAIL"
        )

# Duplicate key values
for _, row in validation.iterrows():
    structural_total += 1

    duplicate_keys = int(row["duplicate_key_rows"])

    if duplicate_keys == 0:
        structural_passed += 1
    else:
        add_issue(
            "Structural Integrity",
            f'{row["table"]}: duplicate key rows',
            duplicate_keys,
            "FAIL"
        )

# Exact duplicates in final staging tables
for _, row in duplicates.iterrows():
    structural_total += 1

    exact_duplicates = int(row["exact_duplicate_rows"])

    if exact_duplicates == 0:
        structural_passed += 1
    else:
        add_issue(
            "Structural Integrity",
            f'{row["table"]}: exact duplicate rows',
            exact_duplicates,
            "FAIL"
        )

add_score(
    "Structural Integrity",
    structural_passed,
    structural_total,
    "Key completeness, duplicate keys, and exact duplicates in final staging"
)


# =========================================================
# 2. DATA TYPE VALIDITY
# =========================================================

types = load_report("data_type_validation_report.csv")

type_passed = int((types["status"] == "PASS").sum())
type_total = len(types)
type_unresolved = int((types["status"] == "CHECK").sum())

for _, row in types[types["status"] != "PASS"].iterrows():
    add_issue(
        "Data Type Validity",
        f'{row["table"]}.{row["column"]}: {row["check"]}',
        row["invalid_rows"],
        row["status"]
    )

add_score(
    "Data Type Validity",
    type_passed,
    type_total,
    "Data type and format validation checks",
    unresolved=type_unresolved
)


# =========================================================
# 3. BUSINESS RULES
# =========================================================

business = load_report("business_rules_report.csv")

business_passed = int((business["status"] == "PASS").sum())
business_total = len(business)
business_unresolved = int((business["status"] == "CHECK").sum())

for _, row in business[business["status"] != "PASS"].iterrows():
    add_issue(
        "Business Rules",
        row["rule"],
        row["invalid_rows"],
        row["status"]
    )

add_score(
    "Business Rules",
    business_passed,
    business_total,
    "PASS rules are validated; CHECK rules require business investigation",
    unresolved=business_unresolved
)


# =========================================================
# 4. CORE REFERENTIAL INTEGRITY
# =========================================================

ref = load_report("referential_integrity_report.csv")

# Geolocation is a reference coverage check, not a core foreign key
core_ref = ref[
    ~ref["relationship"].str.contains("geolocation", case=False, na=False)
]

ref_passed = int((core_ref["status"] == "PASS").sum())
ref_total = len(core_ref)
ref_unresolved = int((core_ref["status"] == "CHECK").sum())

for _, row in core_ref[core_ref["status"] != "PASS"].iterrows():
    add_issue(
        "Core Referential Integrity",
        row["relationship"],
        row["orphan_keys"] + row["null_keys"],
        row["status"]
    )

add_score(
    "Core Referential Integrity",
    ref_passed,
    ref_total,
    "Core relationships between customers, orders, products, sellers, items, payments and reviews",
    unresolved=ref_unresolved
)


# =========================================================
# 5. RAW-STAGING DATE CONSISTENCY
# =========================================================

comparison = load_report("raw_staging_date_comparison.csv")

comparison_passed = int((comparison["status"] == "PASS").sum())
comparison_total = len(comparison)
comparison_unresolved = int((comparison["status"] == "CHECK").sum())

for _, row in comparison[comparison["status"] != "PASS"].iterrows():
    add_issue(
        "Raw-Staging Date Consistency",
        row["column"],
        row["mismatches"],
        row["status"]
    )

add_score(
    "Raw-Staging Date Consistency",
    comparison_passed,
    comparison_total,
    "Comparison of order IDs and five order date columns between Raw and Staging",
    unresolved=comparison_unresolved
)


# =========================================================
# 6. CUSTOMER GEOLOCATION COVERAGE
# =========================================================

customers = load_report(
    "customer_geolocation_coverage_comparison.csv"
)

customer_pass = int(
    customers.loc[
        customers["status"] == "PASS", "customer_rows"
    ].sum()
)

customer_missing = int(
    customers.loc[
        customers["status"] == "SOURCE_MISSING", "customer_rows"
    ].sum()
)

customer_total = customer_pass + customer_missing

customer_zip_pass = int((customers["status"] == "PASS").sum())
customer_zip_missing = int(
    (customers["status"] == "SOURCE_MISSING").sum()
)
customer_zip_total = customer_zip_pass + customer_zip_missing

customer_row_coverage = (
    customer_pass / customer_total * 100
    if customer_total else 0
)

customer_zip_coverage = (
    customer_zip_pass / customer_zip_total * 100
    if customer_zip_total else 0
)

coverage_rows.append({
    "coverage": "Customer Geolocation",
    "matched_rows": customer_pass,
    "source_missing_rows": customer_missing,
    "total_rows": customer_total,
    "row_coverage_percentage": round(customer_row_coverage, 2),
    "matched_zip_prefixes": customer_zip_pass,
    "missing_zip_prefixes": customer_zip_missing,
    "total_zip_prefixes": customer_zip_total,
    "zip_coverage_percentage": round(customer_zip_coverage, 2)
})

if customer_missing:
    add_issue(
        "Customer Geolocation Coverage",
        "Customer ZIP prefixes absent from Raw geolocation reference",
        customer_missing,
        "SOURCE_MISSING"
    )


# =========================================================
# 7. SELLER GEOLOCATION COVERAGE
# =========================================================

sellers = load_report("geolocation_coverage_comparison.csv")

seller_zip_pass = int((sellers["status"] == "PASS").sum())
seller_zip_missing = int(
    (sellers["status"] == "SOURCE_MISSING").sum()
)
seller_zip_total = seller_zip_pass + seller_zip_missing

seller_zip_coverage = (
    seller_zip_pass / seller_zip_total * 100
    if seller_zip_total else 0
)

# Seller row-level counts come from the referential integrity report
seller_ref = ref[
    ref["relationship"].str.contains(
        "sellers -> geolocation", case=False, na=False
    )
]

if not seller_ref.empty:
    seller_total_rows = int(seller_ref.iloc[0]["total_rows"])
    seller_missing_rows = int(seller_ref.iloc[0]["orphan_keys"])
    seller_matched_rows = seller_total_rows - seller_missing_rows
else:
    seller_total_rows = None
    seller_missing_rows = None
    seller_matched_rows = None

seller_row_coverage = (
    seller_matched_rows / seller_total_rows * 100
    if seller_total_rows else None
)

coverage_rows.append({
    "coverage": "Seller Geolocation",
    "matched_rows": seller_matched_rows,
    "source_missing_rows": seller_missing_rows,
    "total_rows": seller_total_rows,
    "row_coverage_percentage": (
        round(seller_row_coverage, 2)
        if seller_row_coverage is not None else None
    ),
    "matched_zip_prefixes": seller_zip_pass,
    "missing_zip_prefixes": seller_zip_missing,
    "total_zip_prefixes": seller_zip_total,
    "zip_coverage_percentage": round(seller_zip_coverage, 2)
})

if seller_missing_rows:
    add_issue(
        "Seller Geolocation Coverage",
        "Seller ZIP prefixes absent from Raw geolocation reference",
        seller_missing_rows,
        "SOURCE_MISSING"
    )



# =========================================================
# 8. COMPLETENESS
# =========================================================

completeness = load_report("completeness_assessment_report.csv")
order_details = load_report("completeness_order_missing_details.csv")
product_details = load_report("completeness_product_missing_details.csv")

classification_counts = (
    completeness.groupby("classification")["missing_rows"]
    .sum()
    .to_dict()
)

optional_missing = int(
    classification_counts.get("OPTIONAL_MISSING", 0)
)

status_dependent = int(
    classification_counts.get("STATUS_DEPENDENT_MISSING", 0)
)

pending_missing = int(
    classification_counts.get("PENDING_REVIEW", 0)
)

unexpected_missing = int(
    classification_counts.get("UNEXPECTED_MISSING_REVIEW", 0)
)

unique_delivered_orders = int(
    order_details.loc[
        order_details["classification"] == "UNEXPECTED_MISSING_REVIEW",
        "order_id"
    ].nunique()
)

affected_products = int(len(product_details))

score_rows.append({
    "dimension": "Completeness",
    "passed_checks": None,
    "unresolved_checks": None,
    "failed_checks": None,
    "total_checks": None,
    "score_percentage": None,
    "note": (
        f"Not numerically scored pending mandatory-field definitions. "
        f"Optional missing cells: {optional_missing}; "
        f"status-dependent missing cells: {status_dependent}; "
        f"delivered orders requiring review: {unique_delivered_orders}; "
        f"delivered missing-date occurrences: {unexpected_missing}; "
        f"products requiring review: {affected_products}; "
        f"product missing cells: {pending_missing}."
    )
})

if unique_delivered_orders:
    add_issue(
        "Completeness",
        "Delivered orders with missing dates (unique orders)",
        unique_delivered_orders,
        "UNEXPECTED_MISSING_REVIEW"
    )

if affected_products:
    add_issue(
        "Completeness",
        "Products with one or more missing attributes",
        affected_products,
        "PENDING_REVIEW"
    )



# =========================================================
# 9. SAVE REPORTS
# =========================================================

scorecard = pd.DataFrame(score_rows)
coverage = pd.DataFrame(coverage_rows)
issues = pd.DataFrame(issue_rows)

scorecard.to_csv(
    BASE / "data_quality_scorecard.csv",
    index=False
)

coverage.to_csv(
    BASE / "geolocation_coverage_scorecard.csv",
    index=False
)

issues.to_csv(
    BASE / "data_quality_open_issues.csv",
    index=False
)


# =========================================================
# 10. DISPLAY RESULTS
# =========================================================

print("\n1. QUALITY DIMENSIONS")
print(scorecard.to_string(index=False))

print("\n2. GEOLOCATION COVERAGE")
print(coverage.to_string(index=False))

print("\n3. OPEN ISSUES")
if issues.empty:
    print("No open issues found.")
else:
    print(issues.to_string(index=False))

print("\nREPORTS SAVED:")
print("data/staging/data_quality_scorecard.csv")
print("data/staging/geolocation_coverage_scorecard.csv")
print("data/staging/data_quality_open_issues.csv")

print("\nFINAL SCORECARD COMPLETED")

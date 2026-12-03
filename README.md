# E-Commerce Data Quality & Engineering Pipeline

## Project Overview

This project implements a data engineering and data quality pipeline using the Brazilian E-Commerce Public Dataset by Olist.

The pipeline focuses on preparing, validating, auditing, and loading e-commerce data into PostgreSQL, followed by dbt staging transformations and automated testing.

The Data Quality component is designed to identify data issues, validate business rules, assess completeness, verify relationships, and generate detailed quality reports without arbitrarily deleting valid business records.

## Data Sources

### Olist Brazilian E-Commerce Dataset

The project uses nine datasets:

- Customers
- Geolocation
- Orders
- Order Items
- Order Payments
- Order Reviews
- Products
- Sellers
- Product Category Translation

### World Bank API

The repository also includes scripts for extracting and transforming Brazilian economic indicators:

- Population
- GDP (current US$)
- Annual Inflation Rate (%)

These scripts are supplementary data extraction and transformation components.

## Technologies

- Python
- Pandas
- PostgreSQL
- SQL
- dbt Core
- dbt PostgreSQL Adapter
- Pytest
- Git & GitHub

## Project Architecture

The main workflow is:

1. Raw Data Validation
2. Staging Preparation
3. Data Cleaning and Duplicate Auditing
4. Data Type Validation
5. Business Rules Validation
6. Referential Integrity Checks
7. Raw vs. Staging Comparison
8. Geolocation Coverage Analysis
9. Missing Values Analysis
10. Completeness Assessment
11. Data Quality Scorecard Generation
12. Automated Python Testing
13. PostgreSQL Data Loading
14. dbt Model Execution
15. dbt Data Quality Testing

## Data Quality Pipeline

The Python pipeline executes 12 stages:

| Stage | Description |
|---|---|
| Prepare Staging | Standardizes and prepares the source datasets |
| Clean Duplicates | Audits duplicate records and cleans exact geolocation duplicates |
| Data Type Validation | Validates expected data types and formats |
| Business Rules Validation | Checks business constraints and date relationships |
| Referential Integrity | Checks relationships between core datasets |
| Staging Duplicates Audit | Audits duplicate records in staging datasets |
| Raw vs Staging Comparison | Compares raw and staging order data |
| Seller Geolocation Coverage | Evaluates seller ZIP code coverage |
| Customer Geolocation Coverage | Evaluates customer ZIP code coverage |
| Missing Values Analysis | Analyzes missing values |
| Completeness Assessment | Classifies missing values by business context |
| Final Data Quality Scorecard | Generates quality metrics and open issues |

### Data Quality Principles

- Preserve valid source records.
- Do not treat every missing value as an error.
- Distinguish optional missing values from unexpected missing values.
- Validate business rules before deciding whether records require correction.
- Preserve review records and audit their composite keys.
- Document source-data limitations and unresolved exceptions.

## PostgreSQL Data Warehouse

The pipeline loads raw and prepared staging datasets into PostgreSQL.

**Database:** `olist_dwh`

**Schemas:**

- `raw`
- `staging`
- `core`
- `analytics`

The loader processes 18 tables:

- 9 raw tables
- 9 staging tables

Database credentials are supplied through environment variables and should never be committed to source control.

## dbt Transformations

The dbt project is located in:

```text
dbt_project/
```

It includes:

- Source definitions for the staging datasets.
- 9 staging SQL models.
- Schema-level tests.
- Referential integrity tests.
- Composite-key uniqueness tests.
- Business rule tests.

The nine staging models are:

- `stg_customers`
- `stg_geolocation`
- `stg_orders`
- `stg_order_items`
- `stg_order_payments`
- `stg_order_reviews`
- `stg_products`
- `stg_sellers`
- `stg_category_translation`

The staging models are configured as views.

## Testing Results

Latest successful pipeline execution:

| Component | Result |
|---|---:|
| Python Tests | 19 Passed |
| dbt Models | 9 Successful |
| dbt Tests | 51 Passed |
| dbt Warnings | 2 |
| dbt Errors | 0 |
| PostgreSQL Tables Loaded | 18 |

The two dbt warnings represent known business rule exceptions, not pipeline execution failures.

- 166 orders have a carrier date earlier than the purchase date.
- 23 orders have a delivered date earlier than the carrier date.
- These exceptions were identified in the source data and retained without automatic correction.
- Both checks are configured as warnings so they remain visible without failing the pipeline.

## Data Quality Findings

### Quality Scorecard

| Dimension | Score |
|---|---:|
| Structural Integrity | 100% |
| Data Type Validity | 100% |
| Business Rules | 88.89% |
| Core Referential Integrity | 100% |
| Raw-Staging Date Consistency | 100% |

Completeness is assessed separately and is not assigned a numerical score because mandatory-field definitions require business confirmation.

### Known Issues

The pipeline identified the following issues:

| Finding | Affected Records |
|---|---:|
| Carrier date before purchase date | 166 |
| Delivered date before carrier date | 23 |
| Customer ZIP prefixes missing from source geolocation reference | 278 |
| Seller ZIP prefixes missing from source geolocation reference | 7 |
| Delivered orders with missing dates | 23 |
| Products with one or more missing attributes | 624 |

These findings are documented for review. They are not automatically corrected or removed.

## Project Structure

```text
E-commerce/
|
+-- data/
|   +-- raw/
|   +-- staging/
|
+-- src/
|   +-- load_olist_to_postgres.py
|   +-- prepare_olist_staging.py
|   +-- extract_world_bank.py
|   +-- transform_world_bank.py
|   +-- exploration and investigation scripts
|
+-- tests/
|   +-- test_data_quality.py
|   +-- test_missing_values.py
|   +-- test_row_counts.py
|
+-- dbt_project/
|   +-- models/
|   |   +-- sources.yml
|   |   +-- staging/
|   +-- tests/
|   +-- dbt_project.yml
|   +-- profiles.yml
|
+-- logs/
+-- run_pipeline.py
+-- requirements.txt
+-- .env.example
+-- .gitignore
+-- README.md
```

## Setup

### Prerequisites

- Python
- PostgreSQL
- dbt Core
- PostgreSQL dbt adapter

### 1. Clone the Repository

```bash
git clone <repository-url>
cd E-commerce
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv-dq
.\.venv-dq\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

Make sure the dbt Core and PostgreSQL adapter versions are installed in the active environment.

### 4. Prepare the Raw Data

Place the nine original Olist CSV files inside:

```text
data/raw/
```
The original dataset files are not included in this repository.

### 5. Configure Environment Variables

Configure the following variables in your PowerShell session:

```powershell
$env:DWH_HOST = "127.0.0.1"
$env:DWH_PORT = "5432"
$env:DWH_USER = "olist_user"
$env:DWH_DB = "olist_dwh"
$env:DWH_PASSWORD = "<your-local-password>"
```

Use your own local database credentials. Never commit real credentials to GitHub.

## Pipeline Execution

Run the complete pipeline from the project root:

```powershell
python .\run_pipeline.py
```

The orchestrator performs:

1. Required raw file checks.
2. Required script and dbt configuration checks.
3. Execution of the 12 Python stages.
4. Pytest execution.
5. PostgreSQL data loading.
6. dbt model execution.
7. dbt test execution.
8. Final execution logging.

### Run Individual Tests

```powershell
python -m pytest .\tests -v
```

### Run dbt Separately

```powershell
dbt debug --project-dir .\dbt_project --profiles-dir .\dbt_project

dbt run --project-dir .\dbt_project --profiles-dir .\dbt_project

dbt test --project-dir .\dbt_project --profiles-dir .\dbt_project
```

## Generated Reports

Data quality reports are generated under:

```text
data/staging/
```

Important reports include:

- `data_quality_scorecard.csv`
- `data_quality_open_issues.csv`
- `business_rules_report.csv`
- `business_rules_exceptions.csv`
- `data_type_validation_report.csv`
- `referential_integrity_report.csv`
- `staging_duplicates_audit.csv`
- `missing_values_analysis.csv`
- `completeness_assessment_report.csv`
- `geolocation_coverage_scorecard.csv`

Pipeline execution logs are stored under:

```text
logs/
```

## Scope and Limitations

This component focuses on data preparation, data quality validation, PostgreSQL loading, dbt staging models, and automated testing.

The two known business rule warnings and source-data completeness issues remain documented for further investigation.

Completeness scoring requires agreed business definitions for mandatory fields.

## Security

- Database passwords must remain outside source control.
- `.env` and local credentials must not be committed.
- Original Olist datasets and generated data files should follow the repository's `.gitignore` rules.

## License and Dataset

The project uses the Brazilian E-Commerce Public Dataset by Olist for educational and analytical purposes.

Refer to the original dataset provider for its applicable terms and licensing information.

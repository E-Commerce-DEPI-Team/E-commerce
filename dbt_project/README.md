# Olist Data Warehouse – Data Modeling & Transformation

A PostgreSQL data warehouse project built with **dbt** to transform the Brazilian E-Commerce Public Dataset (Olist) into an analytics-ready dimensional model.

The project uses a single PostgreSQL database with separate schemas for source, staging, and analytics. The former `OlistDB` / `DataWareHouse` separation is implemented using schemas within one database.

- **Database:** `datawarehouse`
- **Source schema:** `dbo`
- **Staging schema:** `staging`
- **Analytics schema:** `analytics`

## 1. Project Overview

This project implements the data modeling and transformation layer of an Olist analytics solution.

It uses dbt and PostgreSQL to:

- Read prepared source tables from PostgreSQL.
- Build staging views to standardize and prepare source data.
- Create reusable dimension tables.
- Build fact tables at clearly defined business grains.
- Apply data quality tests to validate the resulting models.
- Support incremental processing for fact tables.

The final warehouse follows a dimensional modeling approach with shared dimensions and multiple fact tables.

## 2. Architecture

The data flow is:

```text
                  Olist Source Data
                         |
                         v
             PostgreSQL: datawarehouse
                   schema dbo
                         |
                         v
                 dbt Source Definitions
                         |
                         v
                  Staging Views (9)
               datawarehouse.staging
                         |
                         v
                Dimension Tables (6)
                         |
                         v
                   Fact Tables (4)
                         |
                         v
                Analytics-ready DWH
              datawarehouse.analytics
```

**Database responsibilities**

| Database | Schema | Responsibility |
|---|---|---|
| datawarehouse | dbo | Prepared source tables |
| datawarehouse | staging | dbt staging views |
| datawarehouse | analytics | Dimension and fact tables |

The dbt source definitions reference the `dbo` schema. dbt materializes staging models in `staging` and dimensional models in `analytics`, all within the same PostgreSQL database.

## 3. Technology Stack

- **Database:** PostgreSQL
- **Transformation:** dbt Core 1.12.8
- **Adapter:** dbt-postgres 1.11.0
- **Package management:** uv
- **Python:** Python 3.14.2
- **SQL connectivity:** psycopg2
- **Additional dbt package:** dbt_utils 1.3.0

## 4. Repository Structure

```text
DBT/
├── analyses/
│   └── .gitkeep
├── database/
│   ├── 01_create_staging_schema_and_tables.sql
│   ├── 02_check_staging_row_counts.sql
│   └── 03_analytics_examples.sql
├── data_reference/
│   └── source_data_validation_report.csv
├── macros/
│   ├── clean_text.sql
│   └── generate_schema_name.sql
├── models/
│   ├── staging/
│   │   ├── stg_category_translation.sql
│   │   ├── stg_customers.sql
│   │   ├── stg_geolocation.sql
│   │   ├── stg_order_items.sql
│   │   ├── stg_order_payments.sql
│   │   ├── stg_order_reviews.sql
│   │   ├── stg_orders.sql
│   │   ├── stg_products.sql
│   │   ├── stg_sellers.sql
│   │   └── schema.yml
│   ├── DWH/
│   │   ├── dim_customer.sql
│   │   ├── dim_date.sql
│   │   ├── dim_order_status.sql
│   │   ├── dim_payment_type.sql
│   │   ├── dim_product.sql
│   │   ├── dim_seller.sql
│   │   ├── fact_orders.sql
│   │   ├── fact_payments.sql
│   │   ├── fact_reviews.sql
│   │   ├── fact_sales.sql
│   │   └── schema.yml
│   └── sources.yml
├── seeds/
│   └── .gitkeep
├── snapshots/
│   └── .gitkeep
├── tests/
│   ├── fact_sales_non_negative_amounts.sql
│   ├── order_items_have_parent_order.sql
│   ├── payments_have_parent_order.sql
│   └── reviews_have_parent_order.sql
├── .gitignore
├── dbt_project.yml
├── package-lock.yml
├── packages.yml
├── profiles.yml.example
├── pyproject.toml
├── README.md
├── RUN_ON_WINDOWS.bat
└── uv.lock
```

## 5. Source Data

The project uses nine prepared Olist source tables in the `dbo` schema.

| Source table | Description |
|---|---|
| olist_customers_staging | Customer information |
| olist_orders_staging | Order details and statuses |
| olist_order_items_staging | Items belonging to each order |
| olist_order_payments_staging | Payment records |
| olist_order_reviews_staging | Customer reviews |
| olist_products_staging | Product information |
| olist_sellers_staging | Seller information |
| olist_geolocation_staging | Brazilian geolocation data |
| olist_category_translation_staging | Product category translations |

The source tables must be populated in PostgreSQL before running dbt. They can be created using `database/01_create_staging_schema_and_tables.sql`.

The source data was loaded into PostgreSQL with the following row counts:

| Source table | Rows |
|---|---:|
| olist_category_translation_staging | 71 |
| olist_customers_staging | 99,441 |
| olist_geolocation_staging | 1,000,163 |
| olist_order_items_staging | 112,650 |
| olist_order_payments_staging | 103,886 |
| olist_order_reviews_staging | 99,224 |
| olist_orders_staging | 99,441 |
| olist_products_staging | 32,951 |
| olist_sellers_staging | 3,095 |
| **Total** | **1,550,922** |

## 6. Dimensional Data Model

The warehouse contains **six dimensions** and **four fact tables**.

### 6.1 Dimension Tables

| Dimension | Description |
|---|---|
| dim_customer | Customer attributes and identifiers |
| dim_product | Product attributes and English category names |
| dim_seller | Seller identifiers and attributes |
| dim_order_status | Order status reference values |
| dim_payment_type | Payment type reference values |
| dim_date | Calendar attributes, date keys, and time-based analysis fields |

The `dim_date` table includes:

- Calendar year, quarter, and month.
- Day of month, month name, and day name.
- Year-month label for monthly grouping.
- ISO week number and ISO year.
- Weekend indicator.
- Month start and end indicators.
- Quarter start and end indicators.

These attributes support daily, weekly, monthly, quarterly, and yearly analysis.

### 6.2 Fact Tables

| Fact table | Grain | Description |
|---|---|---|
| fact_sales | One row per order item (`order_id`, `order_item_id`) | Order-item sales and related attributes |
| fact_orders | One row per order (`order_id`) | Order-level metrics and delivery information |
| fact_payments | One row per payment (`order_id`, `payment_sequential`) | Payment-level information |
| fact_reviews | One row per review (`review_id`, `order_id`) | Customer review information |

### 6.3 Dimension Relationships

The fact tables share dimensions where the business context requires them.

| Dimension | fact_sales | fact_orders | fact_payments | fact_reviews |
|---|---|---|---|---|
| dim_customer | Yes | Yes | Yes | Yes |
| dim_product | Yes | No | No | No |
| dim_seller | Yes | No | No | No |
| dim_order_status | Yes | Yes | Yes | Yes |
| dim_payment_type | No | No | Yes | No |
| dim_date | Yes | Yes | Yes | Yes |

The `dim_date` dimension supports multiple date roles, such as purchase, approval, carrier handoff, delivery, estimated delivery, and review-related dates where applicable.

## 7. Modeling and Transformation Decisions

### Separate Fact Tables

Sales, orders, payments, and reviews represent different business processes and have different grains.

They are modeled separately to avoid row multiplication when joining one-to-many business events.

### Fact Table Grain

Each fact table has a defined unique grain:

- `fact_sales`: `order_id` + `order_item_id`
- `fact_orders`: `order_id`
- `fact_payments`: `order_id` + `payment_sequential`
- `fact_reviews`: `review_id` + `order_id`

### Date Dimension

The shared `dim_date` table provides reusable calendar attributes and supports multiple date relationships.

It includes calendar and ISO week attributes, as well as month and quarter boundary indicators, to support flexible time-based reporting and analysis.

### Incremental Models

The four fact tables use incremental materialization with configured unique keys and a 30-day lookback window.

The incremental strategy uses `delete+insert` to update records matching the configured unique keys while processing the selected data window.

The incremental models are configured with `on_schema_change='sync_all_columns'` to synchronize model columns when the schema changes.

The incremental strategy is designed to process recent data changes without rebuilding the entire fact table on every run.

**Incremental limitation:** Changes to records older than the configured lookback window, as well as source deletions, are not automatically guaranteed to be captured by a normal incremental run. A full refresh or a dedicated correction process may be required when historical corrections are needed.

The incremental models have been configured, but a separate second-run incremental behavior test has not yet been documented.

## 8. Data Quality and Testing

The project uses dbt built-in tests, dbt_utils tests, and custom SQL tests to validate data quality, model integrity, and business rules.

### Testing Coverage

The project includes the following data quality checks:

- **Not Null Tests:** Ensure that essential fields do not contain missing values.
- **Uniqueness Tests:** Validate that primary keys and business keys contain no duplicates.
- **Composite Grain Tests:** Ensure that fact tables maintain their defined grain.
- **Accepted Values Tests:** Validate predefined values such as review scores, payment types, and delivery status indicators.
- **Relationship Tests:** Verify referential integrity between fact tables and dimension tables.
- **Parent-Order Tests:** Ensure that order items, payments, and reviews are associated with existing orders.
- **Business Rule Tests:** Validate that sales amounts, item prices, and freight values are non-negative.

### Model Execution Results

The project models were executed successfully in two separate dbt runs.

| Execution | Models | Result |
|---|---:|---|
| Staging models | 9 | PASS |
| DWH models | 10 | PASS |
| **Total models** | **19** | **PASS** |

### Data Test Execution

The final full dbt test execution was completed successfully after the latest model updates.

Commands executed:

```bash
dbt parse
dbt test
```

### Latest Testing Results

| Metric | Result |
|---|---:|
| Total Data Tests | 113 |
| Passed | 113 |
| Failed | 0 |
| Warnings | 0 |
| Skipped | 0 |
| Execution Time | 6.69 seconds |

**Test Status:** All 113 data tests completed successfully.

The results confirm that the tested data quality rules, model constraints, and relationships passed validation against the current dataset.

### Fact Grain Validation

Duplicate checks were executed against the four fact tables in `datawarehouse.analytics`.

| Fact table | Duplicate groups |
|---|---:|
| fact_sales | 0 |
| fact_orders | 0 |
| fact_payments | 0 |
| fact_reviews | 0 |

All four fact tables passed the duplicate-grain validation.

## 9. Warehouse Row Counts

The following row counts were verified in PostgreSQL in the `datawarehouse.analytics` schema.

| Model | Rows |
|---|---:|
| dim_customer | 99,441 |
| dim_product | 32,951 |
| dim_seller | 3,095 |
| dim_order_status | 8 |
| dim_payment_type | 5 |
| dim_date | 1,314 |
| fact_sales | 112,650 |
| fact_orders | 99,441 |
| fact_payments | 103,886 |
| fact_reviews | 99,224 |
| **Total** | **552,015** |

The warehouse contains 19 dbt models in total:

- 9 staging views in `datawarehouse.staging`.
- 10 dimension and fact tables in `datawarehouse.analytics`.

## 10. How to Run the Project

### Prerequisites

- Python 3.14
- A configured Python virtual environment
- PostgreSQL
- dbt Core and dbt-postgres installed in the active environment
- A database named `datawarehouse`
- The nine prepared Olist source tables loaded into the `dbo` schema

### Step 0: Create the Source Tables and Load the CSV Files

Create the source tables using:

```bash
psql -U postgres -d datawarehouse -f database/01_create_staging_schema_and_tables.sql
```

Then load each CSV into its corresponding table using pgAdmin Import/Export or `\copy` in psql.

Example:

```text
\copy dbo.olist_customers_staging FROM 'olist_customers_staging.csv' WITH (FORMAT csv, HEADER true)
```

Check the loaded row counts using:

```bash
psql -U postgres -d datawarehouse -f database/02_check_staging_row_counts.sql
```

### Step 1: Configure the dbt Profile

Copy `profiles.yml.example` to:

```text
%USERPROFILE%\.dbt\profiles.yml        (Windows)
~/.dbt/profiles.yml                     (Linux / macOS)
```

The profile must target the `datawarehouse` database.

Example configuration:

```yaml
olist_dbt:
  target: dev
  outputs:
    dev:
      type: postgres
      host: localhost
      port: 5432
      dbname: datawarehouse
      schema: analytics
      user: YOUR_POSTGRES_USERNAME
      password: YOUR_POSTGRES_PASSWORD
      threads: 4
```

The PostgreSQL user needs permission to create and access the `staging` and `analytics` schemas and to access the `dbo` source schema.

**Important:** Keep actual credentials in the local profile. Never commit real passwords or credentials to the repository.

### Step 2: Activate the Virtual Environment

From the project directory, activate the configured virtual environment.

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If the virtual environment is already active, continue to the next step.

### Step 3: Install dbt Packages

Run:

```powershell
dbt deps
```

### Step 4: Verify the Connection

Run:

```powershell
dbt debug
```

Confirm that the target database is `datawarehouse` and that the connection test succeeds.

### Step 5: Build Models

Run the staging models:

```powershell
dbt run --select path:models/staging
```

Run the dimensional warehouse models:

```powershell
dbt run --select path:models/DWH
```

Run the configured data tests:

```powershell
dbt test
```

### Alternative: Run the Windows Batch File

After configuring the profile and loading the source tables, the project also includes:

```powershell
.\RUN_ON_WINDOWS.bat
```

Review the batch file before using it to confirm its commands and environment requirements.

## 11. Useful dbt Commands

| Command | Purpose |
|---|---|
| `dbt debug` | Verify project and database connection |
| `dbt deps` | Install dbt packages |
| `dbt parse` | Validate project parsing |
| `dbt run` | Build models without running tests |
| `dbt test` | Run data tests |
| `dbt build` | Build models and run tests |
| `dbt compile` | Compile SQL models |
| `dbt docs generate` | Generate dbt documentation |
| `dbt docs serve` | Serve the generated documentation locally |

To run only the fact models:

```powershell
dbt run --select fact_sales fact_orders fact_payments fact_reviews
```

To rebuild the date dimension:

```powershell
dbt run --select dim_date
```

## 12. Example Warehouse Queries

Run the following queries in PostgreSQL against the `datawarehouse` database.

### Sales Summary

```sql
SELECT
    COUNT(*) AS order_item_count,
    SUM(item_total_amount) AS total_sales_amount
FROM analytics.fact_sales;
```

### Orders by Status

```sql
SELECT
    order_status,
    COUNT(*) AS order_count
FROM analytics.fact_orders
GROUP BY order_status
ORDER BY order_count DESC;
```

### Payments by Type

```sql
SELECT
    payment_type,
    COUNT(*) AS payment_count,
    SUM(payment_value) AS total_payment_value
FROM analytics.fact_payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;
```

## 13. Security and Repository Notes

- Actual database credentials must remain outside the repository.
- `profiles.yml.example` contains placeholder values only.
- The local `profiles.yml` should not be committed.
- Generated dbt artifacts, logs, installed packages, and virtual environments should be excluded through `.gitignore`.
- Source data and warehouse database contents are managed in PostgreSQL, not stored as generated database files in this repository.

## 14. Known Limitations

- Incremental fact models use a configured 30-day lookback window.
- Historical changes outside the lookback window may require a full refresh or a dedicated correction process.
- Source deletions are not automatically propagated by the configured incremental strategy.
- Incremental behavior has not yet been independently validated through a documented second-run test.
- The project expects the prepared source tables to exist before dbt execution.
- The date dimension covers the minimum and maximum dates derived from the source event dates; it is not necessarily a full calendar covering every day of the first and last calendar years.

## 15. Final Project Status

The Olist Data Warehouse transformation layer has been successfully implemented and validated using PostgreSQL and dbt.

### Verified Results

- 19 dbt models successfully executed.
- 9 staging views created in `datawarehouse.staging`.
- 6 dimension tables created in `datawarehouse.analytics`.
- 4 fact tables created in `datawarehouse.analytics`.
- All 113 configured data quality tests passed in the latest test execution.
- 0 test failures.
- 0 warnings.
- 0 skipped tests.
- All 10 warehouse table row counts verified in PostgreSQL.
- Fact table grain validation completed with no duplicate groups.
- The `dim_date` model was successfully rebuilt with enhanced calendar attributes.
- Month and quarter boundary indicators were checked and returned expected results.
- dbt project parsing completed successfully.

### Documentation

dbt documentation was successfully generated using `dbt docs generate`, producing the project catalog at `target/catalog.json`.

### Database Architecture

- **Database:** `datawarehouse`
- **Source Schema:** `dbo`
- **Staging Schema:** `staging`
- **Analytics Schema:** `analytics`

**Overall Status:** Successfully implemented, executed, and validated.
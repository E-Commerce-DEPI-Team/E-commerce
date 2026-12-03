# Data Quality & Testing – Handoff Document

## 1. Project Overview

This document describes the Data Quality & Testing component developed for the Olist E-commerce Data Engineering project.

The objective is to validate source data, identify quality issues, apply staging transformations, enforce business rules, and automate data quality testing.

**Git Branch:** `feature/data-quality-testing`

**Pull Request:** #8

## 2. Scope of Work

The delivered component includes:

- Data profiling and quality assessment.
- Missing values and duplicate analysis.
- Data type validation.
- Business rules validation.
- Referential integrity checks.
- Raw-to-staging data comparison.
- PostgreSQL data loading.
- dbt staging models and automated tests.
- Python automated testing.
- Pipeline orchestration.
- GitHub Actions CI configuration.

## 3. Project Structure

| Directory / File | Responsibility |
|---|---|
| `src/` | Data exploration, preparation, and PostgreSQL loading |
| `dbt_project/models/staging/` | dbt staging models and schema tests |
| `dbt_project/tests/` | Custom SQL business and uniqueness tests |
| `tests/` | Python automated tests |
| `data/` | Raw and staging data files |
| `docs/` | Project documentation and reports |
| `run_pipeline.py` | Pipeline orchestration |
| `validate_business_rules.py` | Business rules validation |
| `validate_data_types.py` | Data type validation |
| `.github/workflows/ci.yml` | Continuous Integration workflow |

## 4. Technology Stack

- Python
- Pandas
- PostgreSQL
- dbt Core
- dbt-postgres
- Pytest
- GitHub Actions

## 5. Environment Setup

### Prerequisites

Install the required software:

- Python 3.14 (or a compatible project-supported version)
- PostgreSQL
- Git

### Install Python Dependencies

Create and activate a virtual environment:

```powershell
python -m venv .venv-dq
.\.venv-dq\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### Environment Variables

Configure the following variables before running dbt or database-dependent pipeline stages:

| Variable | Description |
|---|---|
| `DWH_HOST` | PostgreSQL host |
| `DWH_PORT` | PostgreSQL port |
| `DWH_USER` | Database username |
| `DWH_PASSWORD` | Database password |
| `DWH_DB` | Database name |
| `DBT_PROFILES_DIR` | dbt profiles directory |

Use `.env.example` as a reference. Do not commit actual credentials or passwords.

The local PostgreSQL database used during development was `olist_dwh`, with the schemas `raw`, `staging`, `core`, and `analytics`.

## 6. Database and dbt Setup

Ensure PostgreSQL is running and the required database and schemas are available.

The dbt project is located in:

`dbt_project/`

Run dbt commands from the project root:

```powershell
dbt debug --project-dir dbt_project --profiles-dir dbt_project
```

Run staging models:

```powershell
dbt run --project-dir dbt_project --profiles-dir dbt_project
```

Run dbt tests:

```powershell
dbt test --project-dir dbt_project --profiles-dir dbt_project
```

## 7. Python Testing

Run the automated test suite:

```powershell
pytest .\tests -v
```

The test suite covers:

- Data quality validation.
- Missing values.
- Row count consistency.

## 8. Pipeline Execution

The main orchestration script is:

`run_pipeline.py`

Run it from the project root:

```powershell
python run_pipeline.py
```

Database connectivity and environment configuration must be verified before executing database-dependent stages.

## 9. Data Quality Findings

The analysis identified several data quality issues, including:

- Missing order timestamps.
- Missing review titles and messages.
- Missing product attributes.
- Duplicate geolocation records.
- Customer and seller ZIP-code coverage gaps.
- Order timestamp inconsistencies.

Two business-rule checks were configured as warnings:

- `carrier_not_before_purchase`
- `delivered_not_before_carrier`

These exceptions should be reviewed with the team before being treated as resolved.

## 10. Recorded Validation Results

The latest recorded project results were:

| Validation | Result |
|---|---:|
| Python Tests | 19 Passed |
| dbt Models | 9 Successful |
| dbt Tests | 51 Passed |
| dbt Warnings | 2 |
| dbt Errors | 0 |

These are the previously recorded development results. Re-run the tests after integrating the branch into the team's current codebase to confirm the final status.

## 11. Handoff Notes

1. The delivered work is available on `feature/data-quality-testing`.
2. Pull Request #8 contains the proposed integration with the team repository.
3. The branch has not been successfully merged into the current team main branch.
4. Conflicts may exist in shared dbt configuration and staging files.
5. Review those conflicts before integration; do not blindly overwrite either branch.
6. Configure database credentials locally. Never share `.env` files containing secrets.

## 12. Final Handoff Checklist

- [ ] Review the feature branch.
- [ ] Configure PostgreSQL connection variables.
- [ ] Verify database connectivity.
- [ ] Run Python tests.
- [ ] Run dbt models and tests.
- [ ] Review the two business-rule warnings.
- [ ] Resolve integration conflicts with the team.
- [ ] Re-run CI and validation after integration.

---

**Deliverable:** Data Quality & Testing component  
**Branch:** `feature/data-quality-testing`  
**Pull Request:** #8
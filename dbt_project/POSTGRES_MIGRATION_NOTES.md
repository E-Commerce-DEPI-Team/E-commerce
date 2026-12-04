# SQL Server -> PostgreSQL migration notes

Business logic, model names, column names, grains, tests and folder structure are unchanged.
Only T-SQL syntax that PostgreSQL cannot run was translated.

| T-SQL | PostgreSQL | Files |
|---|---|---|
| `TRY_CONVERT(type, x)` | `CAST(x AS type)` (`datetime2(0)` -> `timestamp(0)`) | all `stg_*.sql` |
| `DATEADD(day, n, d)` | `d + n` (date) / `ts - (n * INTERVAL '1 day')` (incremental filter) | `dim_date`, 4 fact models |
| `DATEDIFF(day, a, b)` | `(b - a)` on dates | `dim_date`, `fact_orders`, `fact_sales` |
| `DATEDIFF(hour, a, b)` | hour-boundary difference via `DATE_TRUNC('hour', ...)` (same result as SQL Server) | `fact_orders` |
| `DATEPART(x, d)` | `CAST(EXTRACT(x FROM d) AS int)` | `dim_date` |
| `CONVERT(int, CONVERT(char(8), d, 112))` | `CAST(TO_CHAR(d, 'YYYYMMDD') AS int)` | `dim_date` |
| `ORDER BY x DESC` (NULLs last in SQL Server) | `ORDER BY x DESC NULLS LAST` | `fact_orders` (latest_review) |
| `COUNT_BIG(*)` | `COUNT(*)` | `database/02`, `database/03` |
| `source ... database: OlistDB` | removed (PostgreSQL has no cross-database queries) | `models/sources.yml` |
| `type: sqlserver` + ODBC | `type: postgres` | `profiles.yml.example`, `pyproject.toml` |
| `database/01_...sql` (IF OBJECT_ID / GO / nvarchar / datetime2 / tinyint) | `CREATE SCHEMA/TABLE IF NOT EXISTS`, varchar, timestamp(0), smallint, text | `database/01_...sql` |

Generated locally and excluded from version control: `target/`, `logs/`, `.venv/`, and `dbt_packages/`. The `uv.lock` file is committed to preserve the resolved Python dependency versions.

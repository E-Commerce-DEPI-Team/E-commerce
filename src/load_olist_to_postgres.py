import csv
import logging
import os
import sys
from pathlib import Path

import psycopg2
from psycopg2 import sql

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
STAGING_DIR = BASE_DIR / "data" / "staging"

TABLES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

SCHEMAS = ("raw", "staging")


def get_columns(file_path):
    with file_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.reader(file)
        columns = next(reader, None)

    if not columns:
        raise ValueError(f"Empty CSV or missing header: {file_path}")

    columns = [column.strip() for column in columns]

    if any(not column for column in columns):
        raise ValueError(f"Empty column name: {file_path}")

    if len(columns) != len(set(columns)):
        raise ValueError(f"Duplicate column names: {file_path}")

    return columns


def check_schemas(cursor):
    cursor.execute(
        """
        SELECT schema_name
        FROM information_schema.schemata
        WHERE schema_name IN ('raw', 'staging')
        """
    )

    existing = {row[0] for row in cursor.fetchall()}
    missing = set(SCHEMAS) - existing

    if missing:
        raise RuntimeError(
            f"Missing database schemas: {sorted(missing)}"
        )


def load_table(cursor, schema, table_name, file_path):
    if not file_path.exists():
        raise FileNotFoundError(file_path)

    columns = get_columns(file_path)

    column_definitions = sql.SQL(", ").join(
        sql.SQL("{} TEXT").format(sql.Identifier(column))
        for column in columns
    )

    create_query = sql.SQL(
        "CREATE TABLE IF NOT EXISTS {}.{} ({})"
    ).format(
        sql.Identifier(schema),
        sql.Identifier(table_name),
        column_definitions,
    )

    cursor.execute(create_query)

    cursor.execute(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = %s
          AND table_name = %s
        ORDER BY ordinal_position
        """,
        (schema, table_name),
    )

    existing_columns = [
        row[0] for row in cursor.fetchall()
    ]

    if existing_columns != columns:
        raise RuntimeError(
            f"Column mismatch in {schema}.{table_name}. "
            "Existing table was not modified."
        )

    cursor.execute(
        sql.SQL("TRUNCATE TABLE {}.{}").format(
            sql.Identifier(schema),
            sql.Identifier(table_name),
        )
    )

    copy_query = sql.SQL(
        "COPY {}.{} ({}) "
        "FROM STDIN WITH (FORMAT CSV, HEADER TRUE, NULL '')"
    ).format(
        sql.Identifier(schema),
        sql.Identifier(table_name),
        sql.SQL(", ").join(
            sql.Identifier(column) for column in columns
        ),
    )

    with file_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        cursor.copy_expert(copy_query.as_string(cursor.connection), file)

    cursor.execute(
        sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
            sql.Identifier(schema),
            sql.Identifier(table_name),
        )
    )

    return cursor.fetchone()[0]


def main():
    required_variables = [
        "DWH_HOST",
        "DWH_PORT",
        "DWH_USER",
        "DWH_PASSWORD",
        "DWH_DB",
    ]

    missing_variables = [
        name for name in required_variables
        if not os.getenv(name)
    ]

    if missing_variables:
        raise RuntimeError(
            "Missing environment variables: "
            + ", ".join(missing_variables)
        )

    files_to_check = []

    for table_name, raw_filename in TABLES.items():
        files_to_check.append(
            ("raw", table_name, RAW_DIR / raw_filename)
        )
        files_to_check.append(
            (
                "staging",
                table_name,
                STAGING_DIR / f"olist_{table_name}_staging.csv",
            )
        )

    for schema, table_name, file_path in files_to_check:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Missing {schema}.{table_name}: {file_path}"
            )

    connection = psycopg2.connect(
        host=os.environ["DWH_HOST"],
        port=int(os.environ["DWH_PORT"]),
        user=os.environ["DWH_USER"],
        password=os.environ["DWH_PASSWORD"],
        dbname=os.environ["DWH_DB"],
        connect_timeout=10,
    )

    try:
        with connection.cursor() as cursor:
            check_schemas(cursor)

            print("=== OLIST POSTGRESQL LOADER ===")

            for schema, table_name, file_path in files_to_check:
                rows = load_table(
                    cursor,
                    schema,
                    table_name,
                    file_path,
                )

                print(
                    f"LOADED: {schema}.{table_name} "
                    f"| Rows: {rows:,}"
                )

        connection.commit()
        print("\nTRANSACTION COMMITTED")
        print("ALL TABLES LOADED SUCCESSFULLY")

    except Exception:
        connection.rollback()
        print("\nLOAD FAILED - TRANSACTION ROLLED BACK")
        raise

    finally:
        connection.close()



if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception("OLIST POSTGRESQL LOADER FAILED")
        sys.exit(1)
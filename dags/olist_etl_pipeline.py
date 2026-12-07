import sys
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.email import EmailOperator
from airflow.operators.python import PythonOperator
from airflow.sensors.filesystem import FileSensor
from airflow.utils.email import send_email
sys.path.insert(0, "/opt/airflow/src")
from load_olist_to_postgres import main  # noqa: E402


def failure_email(context):
    send_email(
        to="jnaoum483@gmail.com",
        subject="Olist Pipeline - FAILED",
        html_content=f"""
            <h3>Pipeline Failed!</h3>
            <p>DAG: {context['dag'].dag_id}</p>
            <p>Task: {context['task_instance'].task_id}</p>
            <p>Error: {context.get('exception')}</p>
        """
    )


default_args = {
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "on_failure_callback": failure_email
}


raw_files = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv"
]

staging_files = [
    "olist_category_translation_staging.csv",
    "olist_customers_staging.csv",
    "olist_geolocation_staging.csv",
    "olist_orders_staging.csv",
    "olist_order_items_staging.csv",
    "olist_order_payments_staging.csv",
    "olist_order_reviews_staging.csv",
    "olist_products_staging.csv",
    "olist_sellers_staging.csv"
]


with DAG(
    dag_id="olist_etl_pipeline",
    description="Olist E-commerce Data Warehouse Pipeline",
    start_date=datetime(2026, 12, 7),
    schedule=None,
    catchup=False,
    default_args=default_args,
    tags=["olist", "etl", "dbt"]
) as dag:

    file_sensors = []

    for file in raw_files:
        file_sensors.append(
            FileSensor(
                task_id=f"check_raw_{file.replace('.', '_')}",
                filepath=f"/opt/airflow/data/raw/{file}",
                poke_interval=30,
                timeout=600,
                mode="reschedule"
            )
        )

    for file in staging_files:
        file_sensors.append(
            FileSensor(
                task_id=f"check_staging_{file.replace('.', '_')}",
                filepath=f"/opt/airflow/data/staging/{file}",
                poke_interval=30,
                timeout=600,
                mode="reschedule"
            )
        )

    load_olist_data = PythonOperator(
        task_id="load_olist_data",
        python_callable=main,
        doc_md="Load Olist CSV datasets into the raw and staging schemas in PostgreSQL."
    )

    dbt_deps = BashOperator(
        task_id="dbt_deps",
        bash_command="cd /opt/airflow/dbt_project && dbt deps",
        execution_timeout=timedelta(minutes=10),
        doc_md="Install the dbt packages and dependencies required by the project."
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command="cd /opt/airflow/dbt_project && dbt run",
        execution_timeout=timedelta(minutes=30),
        doc_md="Execute dbt models to transform the data and build the analytics layer."
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="cd /opt/airflow/dbt_project && dbt test",
        retries=1,
        execution_timeout=timedelta(minutes=20),
        doc_md="Run dbt data quality tests to validate the transformed data."
    )

    success_email = EmailOperator(
        task_id="success_email",
        to="jnaoum483@gmail.com",
        subject="Olist Pipeline - SUCCESS",
        html_content="""
            <h3>Pipeline Completed Successfully!</h3>
            <p>All tasks have been completed.</p>
            <p>Data loaded and dbt tests passed.</p>
        """
    )

    file_sensors >> load_olist_data
    load_olist_data >> dbt_deps >> dbt_run >> dbt_test >> success_email

from pathlib import Path
import subprocess
import sys
import logging
import time
from datetime import datetime


# ==================================================
# PROJECT CONFIGURATION
# ==================================================

ROOT_DIR = Path(__file__).resolve().parent
RAW_DIR = ROOT_DIR / "data" / "raw"
STAGING_DIR = ROOT_DIR / "data" / "staging"
LOG_DIR = ROOT_DIR / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S")
LOG_FILE = LOG_DIR / f"pipeline_{RUN_ID}.log"


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("DATA_QUALITY_PIPELINE")


# ==================================================
# REQUIRED RAW FILES
# ==================================================

RAW_FILES = [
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


# ==================================================
# PIPELINE STAGES
# ==================================================

STAGES = [
    {
        "name": "Prepare Staging",
        "script": "src/prepare_olist_staging.py",
        "outputs": [
            "validation_report.csv",
            "olist_customers_staging.csv",
            "olist_geolocation_staging.csv",
            "olist_orders_staging.csv",
            "olist_order_items_staging.csv",
            "olist_order_payments_staging.csv",
            "olist_order_reviews_staging.csv",
            "olist_products_staging.csv",
            "olist_sellers_staging.csv",
            "olist_category_translation_staging.csv"
        ]
    },
    {
        "name": "Clean Duplicates",
        "script": "clean_duplicates.py",
        "outputs": [
            "duplicate_cleaning_report.csv",
            "order_reviews_audited.csv",
            "olist_geolocation_staging.csv",
            "geolocation_clean.csv"
        ]
    },
    {
        "name": "Data Type Validation",
        "script": "validate_data_types.py",
        "outputs": ["data_type_validation_report.csv"]
    },
    {
        "name": "Business Rules Validation",
        "script": "validate_business_rules.py",
        "outputs": [
            "business_rules_report.csv",
            "business_rules_exceptions.csv"
        ]
    },
    {
        "name": "Referential Integrity",
        "script": "check_referential_integrity.py",
        "outputs": ["referential_integrity_report.csv"]
    },
    {
        "name": "Staging Duplicates Audit",
        "script": "audit_staging_duplicates.py",
        "outputs": ["staging_duplicates_audit.csv"]
    },
    {
        "name": "Raw vs Staging Comparison",
        "script": "compare_raw_staging.py",
        "outputs": ["raw_staging_date_comparison.csv"]
    },
    {
        "name": "Seller Geolocation Coverage",
        "script": "compare_geolocation_coverage.py",
        "outputs": ["geolocation_coverage_comparison.csv"]
    },
    {
        "name": "Customer Geolocation Coverage",
        "script": "compare_customer_geolocation.py",
        "outputs": ["customer_geolocation_coverage_comparison.csv"]
    },
    {
        "name": "Missing Values Analysis",
        "script": "analyze_missing_values.py",
        "outputs": ["missing_values_analysis.csv"]
    },
    {
        "name": "Completeness Assessment",
        "script": "assess_completeness.py",
        "outputs": [
            "completeness_assessment_report.csv",
            "completeness_order_missing_details.csv",
            "completeness_product_missing_details.csv"
        ]
    },
    {
        "name": "Final Data Quality Scorecard",
        "script": "calculate_data_quality_score.py",
        "outputs": [
            "data_quality_scorecard.csv",
            "geolocation_coverage_scorecard.csv",
            "data_quality_open_issues.csv"
        ]
    }
]


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def check_raw_files():
    logger.info("Checking required Raw files...")

    missing = [
        filename
        for filename in RAW_FILES
        if not (RAW_DIR / filename).is_file()
    ]

    if missing:
        raise FileNotFoundError(
            "Missing Raw files: " + ", ".join(missing)
        )

    logger.info("All 9 Raw files are available.")


def check_scripts():
    logger.info("Checking pipeline scripts and dbt configuration...")

    missing = []

    required_files = [
        ROOT_DIR / stage["script"]
        for stage in STAGES
    ]

    required_files.extend([
        ROOT_DIR / "src" / "load_olist_to_postgres.py",
        ROOT_DIR / "dbt_project" / "dbt_project.yml",
        ROOT_DIR / "dbt_project" / "profiles.yml",
        Path(sys.executable).parent / "dbt.exe"
    ])

    for file_path in required_files:
        if not file_path.is_file():
            missing.append(str(file_path))

    if missing:
        raise FileNotFoundError(
            "Missing required files:\n" + "\n".join(missing)
        )

    logger.info("All pipeline scripts and dbt files are available.")

def run_stage(stage):
    name = stage["name"]
    script = ROOT_DIR / stage["script"]

    logger.info("=" * 65)
    logger.info("STARTING: %s", name)
    logger.info("=" * 65)

    start_time = time.time()

    subprocess.run(
        [sys.executable, str(script)],
        cwd=ROOT_DIR,
        check=True
    )

    missing_outputs = []
    outdated_outputs = []

    for filename in stage["outputs"]:
        output = STAGING_DIR / filename

        if not output.is_file():
            missing_outputs.append(filename)
        elif output.stat().st_mtime < start_time:
            outdated_outputs.append(filename)

    if missing_outputs:
        raise FileNotFoundError(
            f"{name} did not create: {missing_outputs}"
        )

    if outdated_outputs:
        raise RuntimeError(
            f"{name} produced outdated outputs: {outdated_outputs}"
        )

    elapsed = time.time() - start_time

    logger.info(
        "COMPLETED: %s | Duration: %.2f seconds",
        name,
        elapsed
    )


def run_tests():
    logger.info("=" * 65)
    logger.info("STARTING PYTEST")
    logger.info("=" * 65)

    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests",
            "-v"
        ],
        cwd=ROOT_DIR,
        check=True
    )

    logger.info("ALL PYTEST TESTS PASSED.")
def run_dbt_command(command):
    dbt_exe = Path(sys.executable).parent / "dbt.exe"
    dbt_project = ROOT_DIR / "dbt_project"

    if not dbt_exe.is_file():
        raise FileNotFoundError(f"dbt executable not found: {dbt_exe}")

    logger.info("=" * 65)
    logger.info("STARTING DBT %s", command.upper())
    logger.info("=" * 65)

    subprocess.run(
        [
            str(dbt_exe),
            command,
            "--project-dir", str(dbt_project),
            "--profiles-dir", str(dbt_project)
        ],
        cwd=ROOT_DIR,
        check=True
    )

    logger.info("DBT %s COMPLETED SUCCESSFULLY", command.upper())


# ==================================================
# MAIN PIPELINE
# ==================================================

# ==================================================
# MAIN PIPELINE
# ==================================================

def main():

    pipeline_start = time.time()

    logger.info("#" * 65)
    logger.info("DATA QUALITY PIPELINE STARTED")
    logger.info("Project: %s", ROOT_DIR)
    logger.info("Log file: %s", LOG_FILE)
    logger.info("#" * 65)

    try:

        check_raw_files()
        check_scripts()

        total_stages = len(STAGES)

        for index, stage in enumerate(STAGES, start=1):

            logger.info(
                "PIPELINE PROGRESS: %s/%s",
                index,
                total_stages
            )

            run_stage(stage)

        run_tests()

        logger.info("=" * 65)
        logger.info("STARTING POSTGRESQL DATA LOAD")
        logger.info("=" * 65)

        subprocess.run(
            [sys.executable, str(ROOT_DIR / "src" / "load_olist_to_postgres.py")],
            cwd=ROOT_DIR,
            check=True
        )

        logger.info("POSTGRESQL DATA LOAD COMPLETED SUCCESSFULLY")

        run_dbt_command("run")
        run_dbt_command("test")

        elapsed = time.time() - pipeline_start

        logger.info("#" * 65)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("Total duration: %.2f seconds", elapsed)
        logger.info("Final reports: %s", STAGING_DIR)
        logger.info("#" * 65)

    except subprocess.CalledProcessError as error:

        logger.exception(
            "PIPELINE FAILED: Script returned exit code %s",
            error.returncode
        )

        sys.exit(error.returncode or 1)

    except Exception:

        logger.exception("PIPELINE FAILED.")
        sys.exit(1)


if __name__ == "__main__":
    main()

from pathlib import Path

import duckdb
import pandas as pd

from config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    DUCKDB_PATH,
    create_project_folders,
)


QUALITY_ISSUE_COLUMNS = [
    "check_id",
    "table_name",
    "column_name",
    "issue_type",
    "severity",
    "issue_count",
    "issue_description",
]


INPUT_TABLES = [
    {
        "table_name": "dim_hospital",
        "file_name": "dim_hospital.csv",
        "required_columns": None,
    },
    {
        "table_name": "dim_medication_product",
        "file_name": "dim_medication_product.csv",
        "required_columns": None,
    },
    {
        "table_name": "dim_medication_standard",
        "file_name": "dim_medication_standard.csv",
        "required_columns": None,
    },
    {
        "table_name": "fact_data_quality_issue_hospital",
        "file_name": "fact_data_quality_issue_hospital.csv",
        "required_columns": QUALITY_ISSUE_COLUMNS,
    },
    {
        "table_name": "fact_data_quality_issue_medication",
        "file_name": "fact_data_quality_issue_medication.csv",
        "required_columns": QUALITY_ISSUE_COLUMNS,
    },
    {
        "table_name": "fact_data_quality_issue_standards",
        "file_name": "fact_data_quality_issue_standards.csv",
        "required_columns": QUALITY_ISSUE_COLUMNS,
    },
]


def read_csv_safely(file_path: Path, required_columns: list[str] | None = None) -> pd.DataFrame:
    """
    Read a CSV file as text so IDs like hospital_id and NDC do not lose leading zeros.
    If a quality issue file is empty, return an empty DataFrame with the expected columns.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Missing required input file: {file_path}")

    try:
        df = pd.read_csv(file_path, dtype=str)
    except pd.errors.EmptyDataError:
        if required_columns is None:
            raise ValueError(f"CSV file is empty and has no expected schema: {file_path}")
        df = pd.DataFrame(columns=required_columns)

    if required_columns is not None:
        for column in required_columns:
            if column not in df.columns:
                df[column] = ""

        df = df[required_columns]

    return df


def load_dataframe_as_table(
    con: duckdb.DuckDBPyConnection,
    df: pd.DataFrame,
    table_name: str,
) -> None:
    """
    Load a pandas DataFrame into DuckDB as a physical table.
    Registering the DataFrame avoids Windows file path issues inside SQL strings.
    """
    temp_view_name = f"temp_{table_name}"

    con.register(temp_view_name, df)
    con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM {temp_view_name}")
    con.unregister(temp_view_name)


def load_processed_tables(con: duckdb.DuckDBPyConnection) -> None:
    """
    Load all processed CSV outputs into DuckDB tables.
    """
    for table_config in INPUT_TABLES:
        table_name = table_config["table_name"]
        file_path = PROCESSED_DATA_DIR / table_config["file_name"]
        required_columns = table_config["required_columns"]

        df = read_csv_safely(file_path, required_columns)
        load_dataframe_as_table(con, df, table_name)

        print(f"Loaded {table_name}: {len(df)} rows")


def create_fact_data_quality_issue(con: duckdb.DuckDBPyConnection) -> None:
    """
    Combine hospital, medication product, and medication standards quality checks.
    """
    con.execute(
        """
        CREATE OR REPLACE TABLE fact_data_quality_issue AS
        SELECT
            'Hospital' AS data_domain,
            CURRENT_DATE AS validation_run_date,
            check_id,
            table_name,
            column_name,
            issue_type,
            severity,
            TRY_CAST(issue_count AS INTEGER) AS issue_count,
            issue_description
        FROM fact_data_quality_issue_hospital

        UNION ALL

        SELECT
            'Medication Product' AS data_domain,
            CURRENT_DATE AS validation_run_date,
            check_id,
            table_name,
            column_name,
            issue_type,
            severity,
            TRY_CAST(issue_count AS INTEGER) AS issue_count,
            issue_description
        FROM fact_data_quality_issue_medication

        UNION ALL

        SELECT
            'Medication Standard' AS data_domain,
            CURRENT_DATE AS validation_run_date,
            check_id,
            table_name,
            column_name,
            issue_type,
            severity,
            TRY_CAST(issue_count AS INTEGER) AS issue_count,
            issue_description
        FROM fact_data_quality_issue_standards
        """
    )


def create_reporting_views(con: duckdb.DuckDBPyConnection) -> None:
    """
    Create SQL views that Power BI can use later.
    These views keep dashboard logic out of Power BI as much as possible.
    """
    con.execute(
        """
        CREATE OR REPLACE VIEW vw_data_quality_summary AS
        SELECT
            data_domain,
            table_name,
            severity,
            COUNT(*) AS checks_with_issues,
            SUM(issue_count) AS total_issue_count
        FROM fact_data_quality_issue
        GROUP BY data_domain, table_name, severity
        ORDER BY data_domain, severity
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_data_quality_issue_detail AS
        SELECT
            data_domain,
            validation_run_date,
            check_id,
            table_name,
            column_name,
            issue_type,
            severity,
            issue_count,
            issue_description
        FROM fact_data_quality_issue
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_medication_standard_kpis AS
        SELECT
            COUNT(*) AS total_standards,
            SUM(CASE WHEN standard_status = 'Active Standard' THEN 1 ELSE 0 END) AS active_standards,
            SUM(CASE WHEN standard_status = 'Needs Review' THEN 1 ELSE 0 END) AS needs_review_standards,
            SUM(CASE WHEN standard_status = 'Inactive Listing' THEN 1 ELSE 0 END) AS inactive_listing_standards,
            SUM(CASE WHEN requires_review = 'Yes' THEN 1 ELSE 0 END) AS review_queue_count,
            ROUND(
                100.0 * SUM(CASE WHEN requires_review = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
                1
            ) AS review_queue_rate_pct,
            SUM(
                CASE
                    WHEN rxnorm_concept_id IS NOT NULL AND TRIM(rxnorm_concept_id) <> ''
                    THEN 1
                    ELSE 0
                END
            ) AS standards_with_rxnorm,
            ROUND(
                100.0 * SUM(
                    CASE
                        WHEN rxnorm_concept_id IS NOT NULL AND TRIM(rxnorm_concept_id) <> ''
                        THEN 1
                        ELSE 0
                    END
                ) / NULLIF(COUNT(*), 0),
                1
            ) AS rxnorm_completeness_pct
        FROM dim_medication_standard
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_medication_review_queue AS
        SELECT
            standard_id,
            product_ndc,
            standard_medication_name,
            formulary_group,
            clinical_category,
            standard_status,
            requires_review,
            review_reason,
            rxnorm_concept_id,
            preferred_dose_form,
            preferred_route
        FROM dim_medication_standard
        WHERE requires_review = 'Yes'
        ORDER BY standard_status, review_reason, standard_medication_name
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_medication_standards_by_category AS
        SELECT
            clinical_category,
            formulary_group,
            COUNT(*) AS total_standards,
            SUM(CASE WHEN requires_review = 'Yes' THEN 1 ELSE 0 END) AS standards_requiring_review,
            ROUND(
                100.0 * SUM(CASE WHEN requires_review = 'Yes' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
                1
            ) AS review_rate_pct
        FROM dim_medication_standard
        GROUP BY clinical_category, formulary_group
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_hospital_overview_kpis AS
        SELECT
            COUNT(*) AS total_hospitals,
            COUNT(DISTINCT state) AS states_represented,
            SUM(
                CASE
                    WHEN TRY_CAST(overall_rating AS DOUBLE) IS NOT NULL
                    THEN 1
                    ELSE 0
                END
            ) AS hospitals_with_rating,
            ROUND(AVG(TRY_CAST(overall_rating AS DOUBLE)), 2) AS avg_overall_rating,
            ROUND(
                100.0 * SUM(
                    CASE
                        WHEN TRY_CAST(overall_rating AS DOUBLE) IS NOT NULL
                        THEN 1
                        ELSE 0
                    END
                ) / NULLIF(COUNT(*), 0),
                1
            ) AS rating_completeness_pct,
            SUM(CASE WHEN emergency_services = 'Yes' THEN 1 ELSE 0 END) AS hospitals_with_emergency_services
        FROM dim_hospital
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_hospital_by_state AS
        SELECT
            state,
            COUNT(*) AS hospital_count,
            ROUND(AVG(TRY_CAST(overall_rating AS DOUBLE)), 2) AS avg_overall_rating,
            SUM(
                CASE
                    WHEN TRY_CAST(overall_rating AS DOUBLE) IS NULL
                    THEN 1
                    ELSE 0
                END
            ) AS hospitals_missing_rating,
            SUM(CASE WHEN emergency_services = 'Yes' THEN 1 ELSE 0 END) AS hospitals_with_emergency_services
        FROM dim_hospital
        GROUP BY state
        ORDER BY hospital_count DESC
        """
    )

    con.execute(
        """
        CREATE OR REPLACE VIEW vw_medication_product_profile AS
        SELECT
            product_type,
            marketing_category,
            COUNT(*) AS product_count,
            SUM(
                CASE
                    WHEN rxcui IS NOT NULL AND TRIM(rxcui) <> ''
                    THEN 1
                    ELSE 0
                END
            ) AS products_with_rxcui,
            SUM(CASE WHEN is_active_listing = 'True' THEN 1 ELSE 0 END) AS active_listing_count
        FROM dim_medication_product
        GROUP BY product_type, marketing_category
        ORDER BY product_count DESC
        """
    )


def print_database_summary(con: duckdb.DuckDBPyConnection) -> None:
    """
    Print row counts and sanity checks after the database is built.
    """
    tables = [
        "dim_hospital",
        "dim_medication_product",
        "dim_medication_standard",
        "fact_data_quality_issue",
    ]

    print("\nTable row counts:")
    for table_name in tables:
        row_count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"{table_name}: {row_count}")

    print("\nMedication standard KPIs:")
    print(con.execute("SELECT * FROM vw_medication_standard_kpis").fetchdf())

    print("\nHospital overview KPIs:")
    print(con.execute("SELECT * FROM vw_hospital_overview_kpis").fetchdf())

    print("\nData quality summary:")
    print(con.execute("SELECT * FROM vw_data_quality_summary").fetchdf())


def main() -> None:
    create_project_folders()
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(DUCKDB_PATH))

    try:
        print(f"Building DuckDB database at: {DUCKDB_PATH}")
        load_processed_tables(con)
        create_fact_data_quality_issue(con)
        create_reporting_views(con)
        print_database_summary(con)
        print("\nDuckDB database build complete.")
    finally:
        con.close()


if __name__ == "__main__":
    main()
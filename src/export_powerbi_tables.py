import duckdb
import pandas as pd

from config import DUCKDB_PATH, POWERBI_EXPORT_DIR, create_project_folders


EXPORT_OBJECTS = [
    "dim_hospital",
    "dim_medication_product",
    "dim_medication_standard",
    "fact_data_quality_issue",
    "vw_data_quality_summary",
    "vw_data_quality_issue_detail",
    "vw_medication_standard_kpis",
    "vw_medication_review_queue",
    "vw_medication_standards_by_category",
    "vw_hospital_overview_kpis",
    "vw_hospital_by_state",
    "vw_medication_product_profile",
]


def object_exists(con: duckdb.DuckDBPyConnection, object_name: str) -> bool:
    """
    Check whether a table or view exists in the DuckDB database.
    """
    result = con.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_schema = 'main'
          AND table_name = ?
        """,
        [object_name],
    ).fetchone()

    return result[0] > 0


def export_object_to_csv(
    con: duckdb.DuckDBPyConnection,
    object_name: str,
) -> dict:
    """
    Export one DuckDB table or view to a CSV file for Power BI.
    """
    if not object_exists(con, object_name):
        raise ValueError(f"Cannot export missing DuckDB object: {object_name}")

    df = con.execute(f"SELECT * FROM {object_name}").fetchdf()

    output_path = POWERBI_EXPORT_DIR / f"{object_name}.csv"
    df.to_csv(output_path, index=False)

    return {
        "object_name": object_name,
        "output_file": str(output_path),
        "row_count": len(df),
        "column_count": len(df.columns),
    }


def main() -> None:
    create_project_folders()
    POWERBI_EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    if not DUCKDB_PATH.exists():
        raise FileNotFoundError(
            f"Could not find {DUCKDB_PATH}. Run build_database.py first."
        )

    export_results = []

    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)

    try:
        print(f"Exporting Power BI files from: {DUCKDB_PATH}")
        print(f"Export folder: {POWERBI_EXPORT_DIR}")

        for object_name in EXPORT_OBJECTS:
            result = export_object_to_csv(con, object_name)
            export_results.append(result)
            print(
                f"Exported {result['object_name']}: "
                f"{result['row_count']} rows, {result['column_count']} columns"
            )

    finally:
        con.close()

    summary_df = pd.DataFrame(export_results)
    summary_path = POWERBI_EXPORT_DIR / "export_summary.csv"
    summary_df.to_csv(summary_path, index=False)

    print("\nPower BI export complete.")
    print(f"Export summary saved to: {summary_path}")
    print(f"Total files exported: {len(export_results)}")


if __name__ == "__main__":
    main()
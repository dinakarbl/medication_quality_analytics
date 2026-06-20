import pandas as pd

from config import PROCESSED_DATA_DIR


def add_issue(
    issues: list,
    check_id: str,
    table_name: str,
    column_name: str,
    issue_type: str,
    severity: str,
    issue_count: int,
    issue_description: str,
) -> None:
    """
    Add one data quality result to the issue list.
    A result is only stored when the issue count is greater than zero.
    """
    if issue_count > 0:
        issues.append(
            {
                "check_id": check_id,
                "table_name": table_name,
                "column_name": column_name,
                "issue_type": issue_type,
                "severity": severity,
                "issue_count": issue_count,
                "issue_description": issue_description,
            }
        )


def check_required_columns(df: pd.DataFrame, required_columns: list) -> list:
    """
    Check whether the columns needed for hospital reporting exist.
    """
    issues = []

    for column in required_columns:
        if column not in df.columns:
            add_issue(
                issues=issues,
                check_id=f"HOSP_COL_{column}",
                table_name="dim_hospital",
                column_name=column,
                issue_type="missing_column",
                severity="high",
                issue_count=1,
                issue_description=f"Required column '{column}' is missing from dim_hospital.",
            )

    return issues


def validate_dim_hospital(df: pd.DataFrame) -> pd.DataFrame:
    """
    Run hospital dimension data quality checks.
    These checks do not change the data. They only report potential issues.
    """
    issues = []

    required_columns = [
        "hospital_id",
        "hospital_name",
        "city",
        "state",
        "zip_code",
        "hospital_type",
        "hospital_ownership",
        "emergency_services",
        "overall_rating",
    ]

    issues.extend(check_required_columns(df, required_columns))

    # Stop early if key columns are missing. The rest of the checks depend on them.
    missing_required = [column for column in required_columns if column not in df.columns]
    if missing_required:
        return pd.DataFrame(issues)

    hospital_id = df["hospital_id"].fillna("").astype(str).str.strip()
    hospital_name = df["hospital_name"].fillna("").astype(str).str.strip()
    state = df["state"].fillna("").astype(str).str.strip()
    zip_code = df["zip_code"].fillna("").astype(str).str.strip()
    emergency_services = df["emergency_services"].fillna("").astype(str).str.strip()
    overall_rating = pd.to_numeric(df["overall_rating"], errors="coerce")

    add_issue(
        issues,
        "HOSP_001",
        "dim_hospital",
        "hospital_id",
        "missing_value",
        "high",
        int((hospital_id == "").sum()),
        "Hospital records with missing hospital_id cannot be joined to quality measure tables.",
    )

    add_issue(
        issues,
        "HOSP_002",
        "dim_hospital",
        "hospital_id",
        "duplicate_key",
        "high",
        int(hospital_id[hospital_id != ""].duplicated().sum()),
        "Duplicate hospital_id values can cause incorrect joins and inflated KPI counts.",
    )

    add_issue(
        issues,
        "HOSP_003",
        "dim_hospital",
        "hospital_name",
        "missing_value",
        "medium",
        int((hospital_name == "").sum()),
        "Hospital name is missing, which makes report labels unclear.",
    )

    add_issue(
        issues,
        "HOSP_004",
        "dim_hospital",
        "state",
        "invalid_format",
        "medium",
        int(((state != "") & (state.str.len() != 2)).sum()),
        "State should use a two-letter state abbreviation.",
    )

    add_issue(
        issues,
        "HOSP_005",
        "dim_hospital",
        "zip_code",
        "invalid_format",
        "low",
        int(((zip_code != "") & (~zip_code.str.match(r"^\d{5}$"))).sum()),
        "Zip code should be stored as a five-digit string.",
    )

    add_issue(
        issues,
        "HOSP_006",
        "dim_hospital",
        "overall_rating",
        "missing_value",
        "low",
        int(overall_rating.isna().sum()),
        "Overall rating is missing or not available. This is expected for some hospitals but should be tracked.",
    )

    add_issue(
        issues,
        "HOSP_007",
        "dim_hospital",
        "overall_rating",
        "invalid_range",
        "high",
        int(((overall_rating.notna()) & ((overall_rating < 1) | (overall_rating > 5))).sum()),
        "Overall rating should be between 1 and 5.",
    )

    valid_emergency_values = {"Yes", "No", ""}
    add_issue(
        issues,
        "HOSP_008",
        "dim_hospital",
        "emergency_services",
        "invalid_value",
        "medium",
        int((~emergency_services.isin(valid_emergency_values)).sum()),
        "Emergency services should be Yes, No, or blank if unavailable.",
    )

    return pd.DataFrame(issues)


def main() -> None:
    input_path = PROCESSED_DATA_DIR / "dim_hospital.csv"
    output_path = PROCESSED_DATA_DIR / "fact_data_quality_issue_hospital.csv"

    if not input_path.exists():
        raise FileNotFoundError(
            f"Could not find {input_path}. Run ingest_cms_hospitals.py first."
        )

    hospital_df = pd.read_csv(input_path, dtype=str)
    issues_df = validate_dim_hospital(hospital_df)

    if issues_df.empty:
        print("No data quality issues found for dim_hospital.")
    else:
        issues_df.to_csv(output_path, index=False)

        print("Hospital data quality validation complete.")
        print(f"Issues saved to: {output_path}")
        print(f"Total checks with issues: {len(issues_df)}")
        print("\nIssue summary:")
        print(issues_df[["check_id", "severity", "issue_count", "issue_type", "column_name"]])

    print("\nHospital table profile:")
    print(f"Rows: {len(hospital_df)}")
    print(f"Columns: {len(hospital_df.columns)}")
    print(f"Unique hospital IDs: {hospital_df['hospital_id'].nunique()}")


if __name__ == "__main__":
    main()
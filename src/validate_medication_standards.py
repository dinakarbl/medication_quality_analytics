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
    Only store checks where at least one issue was found.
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
    Check whether the columns needed for medication standards reporting exist.
    """
    issues = []

    for column in required_columns:
        if column not in df.columns:
            add_issue(
                issues=issues,
                check_id=f"STD_COL_{column}",
                table_name="dim_medication_standard",
                column_name=column,
                issue_type="missing_column",
                severity="high",
                issue_count=1,
                issue_description=f"Required column '{column}' is missing from dim_medication_standard.",
            )

    return issues


def validate_dim_medication_standard(df: pd.DataFrame) -> pd.DataFrame:
    """
    Run data quality checks on the synthetic medication standards table.

    These checks help confirm that the standards table is usable for reporting
    and clearly disclosed as synthetic portfolio data.
    """
    issues = []

    required_columns = [
        "standard_id",
        "product_ndc",
        "rxnorm_concept_id",
        "standard_medication_name",
        "active_ingredient",
        "preferred_dose_form",
        "preferred_route",
        "formulary_group",
        "clinical_category",
        "standard_status",
        "requires_review",
        "review_reason",
        "source_system",
        "source_note",
        "effective_start_date",
        "effective_end_date",
    ]

    issues.extend(check_required_columns(df, required_columns))

    missing_required = [column for column in required_columns if column not in df.columns]
    if missing_required:
        return pd.DataFrame(issues)

    standard_id = df["standard_id"].fillna("").astype(str).str.strip()
    product_ndc = df["product_ndc"].fillna("").astype(str).str.strip()
    rxnorm_concept_id = df["rxnorm_concept_id"].fillna("").astype(str).str.strip()
    standard_medication_name = (
        df["standard_medication_name"].fillna("").astype(str).str.strip()
    )
    active_ingredient = df["active_ingredient"].fillna("").astype(str).str.strip()
    preferred_dose_form = df["preferred_dose_form"].fillna("").astype(str).str.strip()
    preferred_route = df["preferred_route"].fillna("").astype(str).str.strip()
    standard_status = df["standard_status"].fillna("").astype(str).str.strip()
    requires_review = df["requires_review"].fillna("").astype(str).str.strip()
    review_reason = df["review_reason"].fillna("").astype(str).str.strip()
    source_note = df["source_note"].fillna("").astype(str).str.strip()
    effective_start_date = df["effective_start_date"].fillna("").astype(str).str.strip()

    add_issue(
        issues,
        "STD_001",
        "dim_medication_standard",
        "standard_id",
        "missing_value",
        "high",
        int((standard_id == "").sum()),
        "Missing standard IDs cannot support a reliable medication standards table.",
    )

    add_issue(
        issues,
        "STD_002",
        "dim_medication_standard",
        "standard_id",
        "duplicate_key",
        "high",
        int(standard_id[standard_id != ""].duplicated().sum()),
        "Duplicate standard IDs can cause incorrect joins and reporting.",
    )

    add_issue(
        issues,
        "STD_003",
        "dim_medication_standard",
        "product_ndc",
        "missing_value",
        "high",
        int((product_ndc == "").sum()),
        "Missing product NDC prevents traceability back to the source medication product.",
    )

    add_issue(
        issues,
        "STD_004",
        "dim_medication_standard",
        "product_ndc",
        "duplicate_reference",
        "medium",
        int(product_ndc[product_ndc != ""].duplicated().sum()),
        "Duplicate product NDCs should be reviewed because one product may be linked to more than one standard.",
    )

    add_issue(
        issues,
        "STD_005",
        "dim_medication_standard",
        "rxnorm_concept_id",
        "missing_value",
        "medium",
        int((rxnorm_concept_id == "").sum()),
        "Missing RxNorm concept IDs should be reviewed before a medication standard is considered complete.",
    )

    add_issue(
        issues,
        "STD_006",
        "dim_medication_standard",
        "standard_medication_name",
        "missing_value",
        "high",
        int((standard_medication_name == "").sum()),
        "Medication standards need a readable medication name for reporting and stakeholder review.",
    )

    add_issue(
        issues,
        "STD_007",
        "dim_medication_standard",
        "active_ingredient",
        "missing_value",
        "medium",
        int((active_ingredient == "").sum()),
        "Missing active ingredient reduces the usefulness of the medication standard.",
    )

    add_issue(
        issues,
        "STD_008",
        "dim_medication_standard",
        "preferred_dose_form",
        "missing_value",
        "medium",
        int((preferred_dose_form == "").sum()),
        "Missing preferred dose form makes the medication standard incomplete.",
    )

    add_issue(
        issues,
        "STD_009",
        "dim_medication_standard",
        "preferred_route",
        "missing_value",
        "medium",
        int((preferred_route == "").sum()),
        "Missing preferred route makes the medication standard incomplete.",
    )

    valid_statuses = {"Active Standard", "Needs Review", "Inactive Listing"}

    add_issue(
        issues,
        "STD_010",
        "dim_medication_standard",
        "standard_status",
        "invalid_value",
        "high",
        int((~standard_status.isin(valid_statuses)).sum()),
        "Standard status should be Active Standard, Needs Review, or Inactive Listing.",
    )

    valid_review_values = {"Yes", "No"}

    add_issue(
        issues,
        "STD_011",
        "dim_medication_standard",
        "requires_review",
        "invalid_value",
        "high",
        int((~requires_review.isin(valid_review_values)).sum()),
        "requires_review should be Yes or No.",
    )

    review_yes_without_reason = (requires_review == "Yes") & (review_reason == "")
    review_no_with_reason = (requires_review == "No") & (review_reason != "")

    add_issue(
        issues,
        "STD_012",
        "dim_medication_standard",
        "requires_review",
        "inconsistent_value",
        "high",
        int((review_yes_without_reason | review_no_with_reason).sum()),
        "requires_review and review_reason should agree.",
    )

    active_with_review = (standard_status == "Active Standard") & (requires_review == "Yes")
    review_status_without_flag = (
        standard_status.isin(["Needs Review", "Inactive Listing"])
        & (requires_review == "No")
    )

    add_issue(
        issues,
        "STD_013",
        "dim_medication_standard",
        "standard_status",
        "inconsistent_value",
        "high",
        int((active_with_review | review_status_without_flag).sum()),
        "standard_status should align with requires_review.",
    )

    missing_synthetic_disclosure = ~source_note.str.lower().str.contains(
        "synthetic",
        na=False,
    )

    add_issue(
        issues,
        "STD_014",
        "dim_medication_standard",
        "source_note",
        "missing_disclosure",
        "high",
        int(missing_synthetic_disclosure.sum()),
        "source_note should clearly disclose that this medication standards table is synthetic.",
    )

    invalid_start_date = pd.to_datetime(
        effective_start_date,
        errors="coerce",
    ).isna()

    add_issue(
        issues,
        "STD_015",
        "dim_medication_standard",
        "effective_start_date",
        "invalid_date",
        "medium",
        int(invalid_start_date.sum()),
        "effective_start_date should be a valid date.",
    )

    return pd.DataFrame(issues)


def print_standards_profile(df: pd.DataFrame) -> None:
    """
    Print useful profile counts so we understand the standards table.
    """
    print("\nMedication standards profile:")
    print(f"Rows: {len(df)}")
    print(f"Unique standard IDs: {df['standard_id'].nunique()}")
    print(f"Unique product NDCs: {df['product_ndc'].nunique()}")

    print("\nStandard status summary:")
    print(df["standard_status"].fillna("Missing").value_counts())

    print("\nRequires review summary:")
    print(df["requires_review"].fillna("Missing").value_counts())

    print("\nTop review reasons:")
    review_reasons = df["review_reason"].fillna("").astype(str).str.strip()
    print(review_reasons[review_reasons != ""].value_counts().head(10))

    print("\nTop formulary groups:")
    print(df["formulary_group"].fillna("Missing").value_counts().head(10))


def main() -> None:
    input_path = PROCESSED_DATA_DIR / "dim_medication_standard.csv"
    output_path = PROCESSED_DATA_DIR / "fact_data_quality_issue_standards.csv"

    if not input_path.exists():
        raise FileNotFoundError(
            f"Could not find {input_path}. Run create_synthetic_standards.py first."
        )

    standards_df = pd.read_csv(input_path, dtype=str)
    issues_df = validate_dim_medication_standard(standards_df)

    # Save the file even if no issues are found, so Power BI has a stable file path.
    issues_df.to_csv(output_path, index=False)

    if issues_df.empty:
        print("No data quality issues found for dim_medication_standard.")
        print(f"Empty issue file saved to: {output_path}")
    else:
        print("Medication standards validation complete.")
        print(f"Issues saved to: {output_path}")
        print(f"Total checks with issues: {len(issues_df)}")

        print("\nIssue summary:")
        print(
            issues_df[
                ["check_id", "severity", "issue_count", "issue_type", "column_name"]
            ]
        )

    print_standards_profile(standards_df)


if __name__ == "__main__":
    main()
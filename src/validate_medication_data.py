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
    Check whether the columns needed for medication reporting exist.
    """
    issues = []

    for column in required_columns:
        if column not in df.columns:
            add_issue(
                issues=issues,
                check_id=f"MED_COL_{column}",
                table_name="dim_medication_product",
                column_name=column,
                issue_type="missing_column",
                severity="high",
                issue_count=1,
                issue_description=f"Required column '{column}' is missing from dim_medication_product.",
            )

    return issues


def validate_dim_medication_product(df: pd.DataFrame) -> pd.DataFrame:
    """
    Run medication product data quality checks.
    These checks do not change the data. They only report potential issues.
    """
    issues = []

    required_columns = [
        "product_ndc",
        "product_id",
        "brand_name",
        "generic_name",
        "labeler_name",
        "product_type",
        "marketing_category",
        "dosage_form",
        "route",
        "finished",
        "listing_expiration_date",
        "rxcui",
        "active_ingredient_names",
        "is_active_listing",
    ]

    issues.extend(check_required_columns(df, required_columns))

    # Stop early if key columns are missing.
    missing_required = [column for column in required_columns if column not in df.columns]
    if missing_required:
        return pd.DataFrame(issues)

    product_ndc = df["product_ndc"].fillna("").astype(str).str.strip()
    product_id = df["product_id"].fillna("").astype(str).str.strip()
    brand_name = df["brand_name"].fillna("").astype(str).str.strip()
    generic_name = df["generic_name"].fillna("").astype(str).str.strip()
    labeler_name = df["labeler_name"].fillna("").astype(str).str.strip()
    dosage_form = df["dosage_form"].fillna("").astype(str).str.strip()
    route = df["route"].fillna("").astype(str).str.strip()
    rxcui = df["rxcui"].fillna("").astype(str).str.strip()
    active_ingredient_names = df["active_ingredient_names"].fillna("").astype(str).str.strip()
    listing_expiration_date = df["listing_expiration_date"].fillna("").astype(str).str.strip()

    # The CSV may store booleans as True/False text, so normalize before checking.
    is_active_listing = (
        df["is_active_listing"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    add_issue(
        issues,
        "MED_001",
        "dim_medication_product",
        "product_ndc",
        "missing_value",
        "high",
        int((product_ndc == "").sum()),
        "Medication product records with missing product_ndc cannot be used as reliable product identifiers.",
    )

    add_issue(
        issues,
        "MED_002",
        "dim_medication_product",
        "product_ndc",
        "duplicate_key",
        "high",
        int(product_ndc[product_ndc != ""].duplicated().sum()),
        "Duplicate product_ndc values can inflate medication product counts and cause incorrect joins.",
    )

    add_issue(
        issues,
        "MED_003",
        "dim_medication_product",
        "product_ndc",
        "invalid_format",
        "medium",
        int(((product_ndc != "") & (~product_ndc.str.match(r"^\d{4,5}-\d{3,4}$"))).sum()),
        "Product NDC should usually follow a labeler-product format such as 12345-678 or 12345-6789.",
    )

    add_issue(
        issues,
        "MED_004",
        "dim_medication_product",
        "product_id",
        "missing_value",
        "medium",
        int((product_id == "").sum()),
        "Missing product_id limits traceability back to the source FDA NDC record.",
    )

    add_issue(
        issues,
        "MED_005",
        "dim_medication_product",
        "brand_name_generic_name",
        "missing_value",
        "medium",
        int(((brand_name == "") & (generic_name == "")).sum()),
        "Medication records should have at least a brand name or generic name for reporting.",
    )

    add_issue(
        issues,
        "MED_006",
        "dim_medication_product",
        "labeler_name",
        "missing_value",
        "low",
        int((labeler_name == "").sum()),
        "Missing labeler names reduce the ability to group products by manufacturer or labeler.",
    )

    add_issue(
        issues,
        "MED_007",
        "dim_medication_product",
        "dosage_form",
        "missing_value",
        "medium",
        int((dosage_form == "").sum()),
        "Missing dosage form can make medication standards incomplete.",
    )

    add_issue(
        issues,
        "MED_008",
        "dim_medication_product",
        "route",
        "missing_value",
        "medium",
        int((route == "").sum()),
        "Missing route can make medication standards incomplete.",
    )

    add_issue(
        issues,
        "MED_009",
        "dim_medication_product",
        "rxcui",
        "missing_value",
        "medium",
        int((rxcui == "").sum()),
        "Missing RxCUI means the NDC product could not be linked to a normalized RxNorm concept in the source data.",
    )

    add_issue(
        issues,
        "MED_010",
        "dim_medication_product",
        "active_ingredient_names",
        "missing_value",
        "medium",
        int((active_ingredient_names == "").sum()),
        "Missing active ingredient names reduce clinical usefulness of medication product reporting.",
    )

    valid_bool_values = {"true", "false", ""}

    add_issue(
        issues,
        "MED_011",
        "dim_medication_product",
        "is_active_listing",
        "invalid_value",
        "high",
        int((~is_active_listing.isin(valid_bool_values)).sum()),
        "is_active_listing should be True, False, or blank if unknown.",
    )

    add_issue(
        issues,
        "MED_012",
        "dim_medication_product",
        "is_active_listing",
        "inactive_listing",
        "low",
        int((is_active_listing == "false").sum()),
        "Inactive or expired NDC listings should be reviewed before use in a medication standards table.",
    )

    add_issue(
        issues,
        "MED_013",
        "dim_medication_product",
        "listing_expiration_date",
        "missing_value",
        "low",
        int((listing_expiration_date == "").sum()),
        "Missing listing expiration dates make it harder to determine whether a product listing is active.",
    )

    return pd.DataFrame(issues)


def print_medication_profile(df: pd.DataFrame) -> None:
    """
    Print useful profile counts so we understand what kind of medication data we pulled.
    """
    print("\nMedication product profile:")
    print(f"Rows: {len(df)}")
    print(f"Unique product NDCs: {df['product_ndc'].nunique()}")
    print(f"Products with RxCUI: {(df['rxcui'].fillna('').astype(str).str.strip() != '').sum()}")
    print(f"Products without RxCUI: {(df['rxcui'].fillna('').astype(str).str.strip() == '').sum()}")

    print("\nTop product types:")
    print(df["product_type"].fillna("Missing").value_counts().head(10))

    print("\nTop marketing categories:")
    print(df["marketing_category"].fillna("Missing").value_counts().head(10))

    print("\nTop dosage forms:")
    print(df["dosage_form"].fillna("Missing").value_counts().head(10))


def main() -> None:
    input_path = PROCESSED_DATA_DIR / "dim_medication_product.csv"
    output_path = PROCESSED_DATA_DIR / "fact_data_quality_issue_medication.csv"

    if not input_path.exists():
        raise FileNotFoundError(
            f"Could not find {input_path}. Run ingest_ndc_products.py first."
        )

    medication_df = pd.read_csv(input_path, dtype=str)
    issues_df = validate_dim_medication_product(medication_df)

    if issues_df.empty:
        print("No data quality issues found for dim_medication_product.")
    else:
        issues_df.to_csv(output_path, index=False)

        print("Medication data quality validation complete.")
        print(f"Issues saved to: {output_path}")
        print(f"Total checks with issues: {len(issues_df)}")
        print("\nIssue summary:")
        print(
            issues_df[
                ["check_id", "severity", "issue_count", "issue_type", "column_name"]
            ]
        )

    print_medication_profile(medication_df)


if __name__ == "__main__":
    main()
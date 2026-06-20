import pandas as pd

from config import PROCESSED_DATA_DIR, REFERENCE_DATA_DIR


def clean_text(value: str) -> str:
    """
    Convert a value into clean text.
    This keeps the rest of the code from repeating fillna and strip logic.
    """
    if pd.isna(value):
        return ""

    return str(value).strip()


def first_semicolon_value(value: str) -> str:
    """
    Some fields contain multiple values separated by semicolons.
    For the standard table, we keep the first value as the primary value.
    """
    text = clean_text(value)
    parts = [part.strip() for part in text.split(";") if part.strip()]

    if not parts:
        return ""

    return parts[0]


def normalize_bool(value: str) -> bool:
    """
    Convert True/False text from CSV into a real boolean.
    """
    return clean_text(value).lower() == "true"


def choose_medication_name(row: pd.Series) -> str:
    """
    Prefer generic name for standards because it is usually better for normalized reporting.
    Use brand name only when generic name is missing.
    """
    generic_name = clean_text(row.get("generic_name", ""))
    brand_name = clean_text(row.get("brand_name", ""))

    if generic_name:
        return generic_name.title()

    if brand_name:
        return brand_name.title()

    return "Unnamed Medication Product"


def assign_formulary_group(product_type: str, marketing_category: str) -> str:
    """
    Create a simple reporting group.
    This is not a real formulary tier. It is only a portfolio reporting category.
    """
    product_type = clean_text(product_type).upper()
    marketing_category = clean_text(marketing_category).upper()

    if "PRESCRIPTION" in product_type:
        return "Prescription"

    if "OTC" in product_type:
        return "OTC"

    if "VACCINE" in product_type:
        return "Vaccine"

    if "PLASMA" in product_type or "CELLULAR" in product_type:
        return "Specialty"

    if "ALLERGENIC" in product_type:
        return "Allergenic"

    if "UNAPPROVED" in marketing_category:
        return "Review Required"

    return "Other"


def assign_clinical_category(text: str) -> str:
    """
    Assign a simple category using keyword matching.
    This is only for dashboard grouping, not clinical decision support.
    """
    text = clean_text(text).lower()

    category_keywords = {
        "Pain / Fever": ["acetaminophen", "ibuprofen", "naproxen", "aspirin"],
        "Antibiotic": ["amoxicillin", "azithromycin", "cephalexin", "doxycycline"],
        "Diabetes": ["insulin", "metformin", "glipizide", "semaglutide"],
        "Respiratory": ["albuterol", "fluticasone", "budesonide", "ipratropium"],
        "Cardiovascular": ["atorvastatin", "lisinopril", "metoprolol", "amlodipine"],
        "Gastrointestinal": ["omeprazole", "famotidine", "pantoprazole", "loperamide"],
        "Dermatology": ["hydrocortisone", "salicylic", "benzoyl", "ketoconazole"],
        "Allergy": ["cetirizine", "loratadine", "diphenhydramine", "fexofenadine"],
    }

    for category, keywords in category_keywords.items():
        if any(keyword in text for keyword in keywords):
            return category

    return "General Medication"


def build_review_reason(row: pd.Series) -> str:
    """
    Explain why a medication standard needs review.
    This makes the dashboard more useful than just showing Yes/No.
    """
    reasons = []

    if clean_text(row.get("rxcui", "")) == "":
        reasons.append("Missing RxCUI mapping")

    if clean_text(row.get("route", "")) == "":
        reasons.append("Missing route")

    if clean_text(row.get("dosage_form", "")) == "":
        reasons.append("Missing dosage form")

    if clean_text(row.get("active_ingredient_names", "")) == "":
        reasons.append("Missing active ingredient")

    if not normalize_bool(row.get("is_active_listing", "")):
        reasons.append("Inactive or expired listing")

    marketing_category = clean_text(row.get("marketing_category", "")).upper()

    if "UNAPPROVED" in marketing_category:
        reasons.append("Unapproved marketing category")

    return "; ".join(reasons)


def assign_standard_status(review_reason: str, is_active_listing: bool) -> str:
    """
    Convert review logic into a simple status for reporting.
    """
    if not is_active_listing:
        return "Inactive Listing"

    if review_reason:
        return "Needs Review"

    return "Active Standard"


def create_medication_standards(
    product_df: pd.DataFrame,
    max_standards: int = 750,
) -> pd.DataFrame:
    """
    Build a synthetic medication standards table from FDA NDC product records.

    We intentionally include both clean records and review records.
    That helps the Power BI dashboard show a realistic review queue.
    """
    df = product_df.copy()

    for column in df.columns:
        df[column] = df[column].fillna("").astype(str).str.strip()

    df["has_rxcui"] = df["rxcui"] != ""
    df["has_route"] = df["route"] != ""
    df["has_dosage_form"] = df["dosage_form"] != ""
    df["has_ingredient"] = df["active_ingredient_names"] != ""
    df["is_active_bool"] = df["is_active_listing"].str.lower() == "true"
    df["is_unapproved"] = df["marketing_category"].str.upper().str.contains(
        "UNAPPROVED",
        na=False,
    )

    good_candidates = df[
        df["has_rxcui"]
        & df["has_route"]
        & df["has_dosage_form"]
        & df["has_ingredient"]
        & df["is_active_bool"]
        & ~df["is_unapproved"]
    ].copy()

    review_candidates = df[~df.index.isin(good_candidates.index)].copy()

    good_count = min(500, max_standards, len(good_candidates))
    review_count = max_standards - good_count

    selected_df = pd.concat(
        [
            good_candidates.head(good_count),
            review_candidates.head(review_count),
        ],
        ignore_index=True,
    )

    selected_df = selected_df.drop_duplicates(subset=["product_ndc"]).reset_index(drop=True)

    standards = []

    for index, row in selected_df.iterrows():
        medication_name = choose_medication_name(row)
        ingredient_text = clean_text(row.get("active_ingredient_names", ""))
        review_reason = build_review_reason(row)
        is_active_listing = normalize_bool(row.get("is_active_listing", ""))
        standard_status = assign_standard_status(review_reason, is_active_listing)

        standards.append(
            {
                "standard_id": f"STD{index + 1:06d}",
                "product_ndc": clean_text(row.get("product_ndc", "")),
                "rxnorm_concept_id": first_semicolon_value(row.get("rxcui", "")),
                "standard_medication_name": medication_name,
                "brand_name": clean_text(row.get("brand_name", "")).title(),
                "generic_name": clean_text(row.get("generic_name", "")).title(),
                "active_ingredient": first_semicolon_value(ingredient_text).title(),
                "preferred_dose_form": clean_text(row.get("dosage_form", "")).title(),
                "preferred_route": first_semicolon_value(row.get("route", "")).title(),
                "product_type": clean_text(row.get("product_type", "")).title(),
                "marketing_category": clean_text(row.get("marketing_category", "")).title(),
                "formulary_group": assign_formulary_group(
                    row.get("product_type", ""),
                    row.get("marketing_category", ""),
                ),
                "clinical_category": assign_clinical_category(
                    f"{medication_name} {ingredient_text}"
                ),
                "standard_status": standard_status,
                "requires_review": "Yes" if review_reason else "No",
                "review_reason": review_reason,
                "source_system": "Synthetic Medication Standards",
                "source_note": (
                    "Synthetic reference table created from public FDA NDC records "
                    "for portfolio analytics only."
                ),
                "effective_start_date": "2026-01-01",
                "effective_end_date": "",
            }
        )

    return pd.DataFrame(standards)


def main() -> None:
    input_path = PROCESSED_DATA_DIR / "dim_medication_product.csv"
    reference_output_path = REFERENCE_DATA_DIR / "synthetic_medication_standards.csv"
    processed_output_path = PROCESSED_DATA_DIR / "dim_medication_standard.csv"

    if not input_path.exists():
        raise FileNotFoundError(
            f"Could not find {input_path}. Run ingest_ndc_products.py first."
        )

    product_df = pd.read_csv(input_path, dtype=str)
    standards_df = create_medication_standards(product_df, max_standards=750)

    standards_df.to_csv(reference_output_path, index=False)
    standards_df.to_csv(processed_output_path, index=False)

    print("Synthetic medication standards created.")
    print(f"Reference file saved to: {reference_output_path}")
    print(f"Processed file saved to: {processed_output_path}")
    print(f"Rows created: {len(standards_df)}")

    print("\nStandard status summary:")
    print(standards_df["standard_status"].value_counts())

    print("\nRequires review summary:")
    print(standards_df["requires_review"].value_counts())

    print("\nTop clinical categories:")
    print(standards_df["clinical_category"].value_counts().head(10))

    print("\nPreview:")
    print(
        standards_df[
            [
                "standard_id",
                "standard_medication_name",
                "rxnorm_concept_id",
                "preferred_dose_form",
                "preferred_route",
                "standard_status",
                "requires_review",
                "review_reason",
            ]
        ].head(10)
    )


if __name__ == "__main__":
    main()
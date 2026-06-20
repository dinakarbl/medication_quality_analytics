import json
from typing import Any

import pandas as pd
import requests

from config import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    OPENFDA_NDC_API_URL,
    create_project_folders,
)


def fetch_ndc_products(max_rows: int = 3000, page_size: int = 1000) -> list[dict[str, Any]]:
    """
    Fetch finished drug product records from the openFDA NDC endpoint.

    We intentionally pull a limited sample for this portfolio project.
    The goal is to build a realistic analytics pipeline, not download the full FDA dataset.
    """
    all_records = []
    skip = 0

    while skip < max_rows:
        params = {
            "search": "finished:true",
            "limit": page_size,
            "skip": skip,
        }

        print(f"Fetching NDC rows {skip} to {skip + page_size}...")

        response = requests.get(OPENFDA_NDC_API_URL, params=params, timeout=60)

        if response.status_code != 200:
            print("openFDA API request failed.")
            print(f"Status code: {response.status_code}")
            print(f"URL: {response.url}")
            print("Response preview:")
            print(response.text[:1000])
            response.raise_for_status()

        response_json = response.json()

        if "results" not in response_json:
            raise ValueError(
                f"openFDA response did not include a results key. Keys found: {response_json.keys()}"
            )

        records = response_json["results"]

        if not records:
            break

        all_records.extend(records)

        if len(records) < page_size:
            break

        skip += page_size

    return all_records[:max_rows]


def list_to_text(value: Any) -> str:
    """
    Convert a list field from the API into readable text.
    Example: ['ORAL', 'INTRAVENOUS'] becomes 'ORAL; INTRAVENOUS'
    """
    if isinstance(value, list):
        return "; ".join(str(item).strip() for item in value if item is not None)

    if value is None:
        return ""

    return str(value).strip()


def get_openfda_list(record: dict[str, Any], field_name: str) -> str:
    """
    Safely pull a list field from the nested openfda object.
    Example fields include rxcui and manufacturer_name.
    """
    openfda_data = record.get("openfda", {})

    if not isinstance(openfda_data, dict):
        return ""

    return list_to_text(openfda_data.get(field_name, []))


def get_active_ingredient_values(record: dict[str, Any], field_name: str) -> str:
    """
    Active ingredients are stored as a list of dictionaries.
    This pulls either ingredient names or strengths into readable text.
    """
    ingredients = record.get("active_ingredients", [])

    if not isinstance(ingredients, list):
        return ""

    values = []

    for ingredient in ingredients:
        if isinstance(ingredient, dict):
            value = str(ingredient.get(field_name, "")).strip()
            if value:
                values.append(value)

    return "; ".join(values)


def clean_ndc_products(records: list[dict[str, Any]]) -> pd.DataFrame:
    """
    Convert raw openFDA NDC records into a clean medication product table.
    """
    cleaned_rows = []

    for record in records:
        cleaned_rows.append(
            {
                "product_ndc": record.get("product_ndc", ""),
                "product_id": record.get("product_id", ""),
                "brand_name": record.get("brand_name", ""),
                "generic_name": record.get("generic_name", ""),
                "labeler_name": record.get("labeler_name", ""),
                "manufacturer_name": get_openfda_list(record, "manufacturer_name"),
                "product_type": record.get("product_type", ""),
                "marketing_category": record.get("marketing_category", ""),
                "dosage_form": record.get("dosage_form", ""),
                "route": list_to_text(record.get("route", [])),
                "finished": record.get("finished", None),
                "marketing_start_date": record.get("marketing_start_date", ""),
                "listing_expiration_date": record.get("listing_expiration_date", ""),
                "application_number": record.get("application_number", ""),
                "rxcui": get_openfda_list(record, "rxcui"),
                "active_ingredient_names": get_active_ingredient_values(record, "name"),
                "active_ingredient_strengths": get_active_ingredient_values(record, "strength"),
            }
        )

    ndc_df = pd.DataFrame(cleaned_rows)

    # Standardize text columns
    text_columns = [
        "product_ndc",
        "product_id",
        "brand_name",
        "generic_name",
        "labeler_name",
        "manufacturer_name",
        "product_type",
        "marketing_category",
        "dosage_form",
        "route",
        "marketing_start_date",
        "listing_expiration_date",
        "application_number",
        "rxcui",
        "active_ingredient_names",
        "active_ingredient_strengths",
    ]

    for column in text_columns:
        ndc_df[column] = ndc_df[column].fillna("").astype(str).str.strip()

    # Remove duplicate product records
    ndc_df = ndc_df.drop_duplicates(subset=["product_ndc"]).reset_index(drop=True)

    # Convert listing expiration date from YYYYMMDD into a readable date
    expiration_date = pd.to_datetime(
        ndc_df["listing_expiration_date"],
        format="%Y%m%d",
        errors="coerce",
    )

    today = pd.Timestamp.today().normalize()

    ndc_df["listing_expiration_dt"] = expiration_date.dt.date.astype("string").fillna("")
    ndc_df["is_active_listing"] = expiration_date.ge(today)

    return ndc_df


def main() -> None:
    create_project_folders()

    raw_output_path = RAW_DATA_DIR / "ndc_products_raw.json"
    processed_output_path = PROCESSED_DATA_DIR / "dim_medication_product.csv"

    records = fetch_ndc_products(max_rows=3000, page_size=1000)

    with open(raw_output_path, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=2)

    ndc_df = clean_ndc_products(records)
    ndc_df.to_csv(processed_output_path, index=False)

    print("\nNDC medication product ingestion complete.")
    print(f"Raw file saved to: {raw_output_path}")
    print(f"Processed file saved to: {processed_output_path}")
    print(f"Raw records fetched: {len(records)}")
    print(f"Processed rows: {len(ndc_df)}")
    print(f"Products with RxCUI mapping: {(ndc_df['rxcui'] != '').sum()}")
    print(f"Active listings: {ndc_df['is_active_listing'].sum()}")

    print("\nPreview:")
    print(
        ndc_df[
            [
                "product_ndc",
                "brand_name",
                "generic_name",
                "dosage_form",
                "route",
                "product_type",
                "rxcui",
                "is_active_listing",
            ]
        ].head()
    )


if __name__ == "__main__":
    main()
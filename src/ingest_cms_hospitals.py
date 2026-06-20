import requests
import pandas as pd

from config import (
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    CMS_PROVIDER_API_BASE_URL,
    CMS_HOSPITAL_GENERAL_INFO_ID,
    create_project_folders,
)


def extract_rows_from_response(response_json: dict) -> list:
    """
    CMS API responses can sometimes wrap rows differently.
    This function safely finds the actual list of hospital records.
    """
    if "results" in response_json and isinstance(response_json["results"], list):
        return response_json["results"]

    if (
        "results" in response_json
        and isinstance(response_json["results"], dict)
        and "results" in response_json["results"]
    ):
        return response_json["results"]["results"]

    raise ValueError(f"Could not find rows in API response. Keys found: {response_json.keys()}")


def fetch_cms_dataset(dataset_id: str, limit: int = 500) -> pd.DataFrame:
    """
    Pull one CMS Provider Data Catalog dataset into a pandas DataFrame.
    We use paging so the code still works if the dataset grows.
    """
    all_rows = []
    offset = 0

    while True:
        url = f"{CMS_PROVIDER_API_BASE_URL}/{dataset_id}/0"
        params = {
            "offset": offset,
            "limit": limit,
        }

        print(f"Fetching rows {offset} to {offset + limit}...")

        response = requests.get(url, params=params, timeout=60)

        if response.status_code != 200:
            print("CMS API request failed.")
            print(f"Status code: {response.status_code}")
            print(f"URL: {response.url}")
            print("Response preview:")
            print(response.text[:1000])
            response.raise_for_status()

        response_json = response.json()
        rows = extract_rows_from_response(response_json)

        if not rows:
            break

        all_rows.extend(rows)
        offset += limit

        if len(rows) < limit:
            break

    return pd.DataFrame(all_rows)


def clean_hospital_general_info(df: pd.DataFrame) -> pd.DataFrame:
    """
    Keep the hospital columns we need for reporting.
    Rename them into clear analytics-friendly names.
    """
    print("Raw columns from CMS:")
    print(df.columns.tolist())

    selected_columns = {
        "facility_id": "hospital_id",
        "facility_name": "hospital_name",
        "address": "address",
        "citytown": "city",
        "state": "state",
        "zip_code": "zip_code",
        "countyparish": "county",
        "telephone_number": "phone_number",
        "hospital_type": "hospital_type",
        "hospital_ownership": "hospital_ownership",
        "emergency_services": "emergency_services",
        "meets_criteria_for_birthing_friendly_designation": "birthing_friendly",
        "hospital_overall_rating": "overall_rating",
    }

    available_columns = {
        source: target
        for source, target in selected_columns.items()
        if source in df.columns
    }

    missing_columns = [
        source
        for source in selected_columns
        if source not in df.columns
    ]

    if missing_columns:
        print("Warning: These expected columns were not found:")
        print(missing_columns)

    clean_df = df[list(available_columns.keys())].rename(columns=available_columns)

    # Standardize text fields
    text_columns = [
        "hospital_id",
        "hospital_name",
        "address",
        "city",
        "state",
        "zip_code",
        "county",
        "phone_number",
        "hospital_type",
        "hospital_ownership",
        "emergency_services",
        "birthing_friendly",
    ]

    for column in text_columns:
        if column in clean_df.columns:
            clean_df[column] = clean_df[column].astype(str).str.strip()

    # Convert rating into a number where possible.
    # CMS sometimes stores unavailable values as text like "Not Available".
    if "overall_rating" in clean_df.columns:
        clean_df["overall_rating"] = pd.to_numeric(
            clean_df["overall_rating"],
            errors="coerce"
        )

    # Remove exact duplicate rows if any exist
    clean_df = clean_df.drop_duplicates()

    return clean_df


def main() -> None:
    create_project_folders()

    raw_output_path = RAW_DATA_DIR / "hospital_general_information.csv"
    processed_output_path = PROCESSED_DATA_DIR / "dim_hospital.csv"

    hospital_df = fetch_cms_dataset(CMS_HOSPITAL_GENERAL_INFO_ID)
    hospital_df.to_csv(raw_output_path, index=False)

    clean_hospital_df = clean_hospital_general_info(hospital_df)
    clean_hospital_df.to_csv(processed_output_path, index=False)

    print("\nCMS hospital ingestion complete.")
    print(f"Raw file saved to: {raw_output_path}")
    print(f"Processed file saved to: {processed_output_path}")
    print(f"Raw rows: {len(hospital_df)}")
    print(f"Processed rows: {len(clean_hospital_df)}")
    print("\nPreview:")
    print(clean_hospital_df.head())


if __name__ == "__main__":
    main()
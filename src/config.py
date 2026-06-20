from pathlib import Path

# Project root folder
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Main folders
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REFERENCE_DATA_DIR = DATA_DIR / "reference"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
POWERBI_EXPORT_DIR = OUTPUTS_DIR / "powerbi_exports"

# Database file
DUCKDB_PATH = OUTPUTS_DIR / "medication_quality.duckdb"


def create_project_folders() -> None:
    """
    Create required project folders if they do not already exist.
    This helps the project run safely on a new machine.
    """
    folders = [
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        REFERENCE_DATA_DIR,
        OUTPUTS_DIR,
        POWERBI_EXPORT_DIR,
    ]

    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)

# CMS Provider Data Catalog dataset IDs
CMS_HOSPITAL_GENERAL_INFO_ID = "xubh-q36u"

# CMS API base URL
CMS_PROVIDER_API_BASE_URL = "https://data.cms.gov/provider-data/api/1/datastore/query"

# openFDA NDC API
OPENFDA_NDC_API_URL = "https://api.fda.gov/drug/ndc.json"
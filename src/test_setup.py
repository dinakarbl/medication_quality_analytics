from config import create_project_folders, RAW_DATA_DIR, PROCESSED_DATA_DIR, DUCKDB_PATH


def main() -> None:
    create_project_folders()

    print("Project folders are ready.")
    print(f"Raw data folder: {RAW_DATA_DIR}")
    print(f"Processed data folder: {PROCESSED_DATA_DIR}")
    print(f"DuckDB path: {DUCKDB_PATH}")


if __name__ == "__main__":
    main()
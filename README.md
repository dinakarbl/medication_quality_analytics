# Medication Standards & Hospital Quality Analytics Data Product

An end to end healthcare analytics portfolio project that simulates a medication standards data product and hospital quality reporting workflow using public healthcare datasets, Python data validation, DuckDB SQL modeling, and Power BI dashboards.

This project was built to demonstrate skills relevant to healthcare data analyst roles, including SQL based reporting, data quality monitoring, KPI development, medication reference data analysis, stakeholder friendly dashboards, and operational improvement framing.

## Project Summary

The project combines public FDA National Drug Code medication product data, public CMS hospital provider quality data, and a synthetic medication standards reference table to create a healthcare analytics pipeline.

The final Power BI dashboard includes four report pages:

1. Medication Standards Overview
2. Hospital Quality Overview
3. Data Quality Monitoring
4. Improvement Opportunities

## Important Data Note

Medication standards in this project are synthetic and created from public FDA NDC records for portfolio analytics only.

This project does not use real EHR data, real HCA Healthcare data, real pharmacy order data, patient level data, protected health information, or clinical decision support rules.

## Business Problem

Healthcare organizations depend on clean medication reference data and reliable quality reporting. Incomplete medication mappings, inactive product listings, missing dosage or route information, and incomplete hospital quality ratings can reduce confidence in operational dashboards and stakeholder reporting.

This project simulates how a data analyst could build a central data product that monitors medication standard completeness, tracks quality issues, and surfaces improvement opportunities for business and clinical stakeholders.

## Key Questions Answered

* How many medication standards are active, inactive, or require review?
* What percentage of medication standards have RxNorm mappings?
* Which review reasons are most common?
* Which medication product types dominate the FDA NDC sample?
* How complete are CMS hospital overall ratings across states?
* Which data domains have the highest validation issue volume?
* Which validation rules should be prioritized for review?

## Data Sources

### Public FDA NDC Medication Product Data

Used to create the medication product dimension. Key fields include:

* Product NDC
* Brand name
* Generic name
* Product type
* Marketing category
* Dosage form
* Route
* RxCUI mappings where available
* Active ingredient names
* Listing expiration information

### Public CMS Hospital Provider Data

Used to create the hospital dimension and hospital quality overview. Key fields include:

* Hospital ID
* Hospital name
* State
* Hospital type
* Ownership
* Emergency services
* Overall hospital rating

### Synthetic Medication Standards Table

Created from public FDA NDC product records to simulate a central medication standards data product. Key fields include:

* Standard ID
* Product NDC
* RxNorm concept ID
* Standard medication name
* Preferred dose form
* Preferred route
* Formulary group
* Clinical category
* Standard status
* Review flag
* Review reason

## Tech Stack

* Python: ingestion, cleaning, validation, synthetic standards generation
* pandas: data transformation and profiling
* requests: public API ingestion
* DuckDB: local analytical warehouse and SQL reporting views
* SQL: dimensional tables, KPI views, quality summary views
* Power BI Desktop: dashboard design and reporting
* GitHub: project documentation and code repository

## Project Architecture

```text
Public CMS API + openFDA NDC API
        ↓
Python ingestion scripts
        ↓
Raw data files
        ↓
Python cleaning and validation
        ↓
Processed dimension and quality issue CSVs
        ↓
DuckDB analytical database
        ↓
SQL reporting views
        ↓
Power BI dashboard
```

## Folder Structure

```text
medication_quality_analytics/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── reference/
│
├── src/
│   ├── config.py
│   ├── ingest_cms_hospitals.py
│   ├── ingest_ndc_products.py
│   ├── validate_hospital_data.py
│   ├── validate_medication_data.py
│   ├── create_synthetic_standards.py
│   ├── validate_medication_standards.py
│   ├── build_database.py
│   └── export_powerbi_tables.py
│
├── outputs/
│   └── powerbi_exports/
│
├── powerbi/
│   ├── Medication_Quality_Analytics_Dashboard.pbix
│   └── screenshots/
│
└── docs/
```

## Documentation

Additional project documentation is available in the `docs/` folder:

* [Business Requirements](docs/business_requirements.md)
* [Data Dictionary](docs/data_dictionary.md)
* [Validation Rules](docs/validation_rules.md)


## Data Pipeline Steps

### 1. CMS Hospital Data Ingestion

The CMS hospital provider dataset is pulled through the CMS Provider Data API. The script creates:

* `data/raw/hospital_general_information.csv`
* `data/processed/dim_hospital.csv`

### 2. FDA NDC Medication Product Ingestion

The openFDA NDC API is used to pull public medication product records. The script flattens nested fields such as active ingredients and RxCUI values. The script creates:

* `data/raw/ndc_products_raw.json`
* `data/processed/dim_medication_product.csv`

### 3. Synthetic Medication Standards Generation

A synthetic medication standards table is created from FDA NDC records. The logic assigns standard status, review flags, formulary group, clinical category, and review reasons. The script creates:

* `data/reference/synthetic_medication_standards.csv`
* `data/processed/dim_medication_standard.csv`

### 4. Data Quality Validation

Python validation scripts check for missing identifiers, duplicate keys, missing RxNorm mappings, inactive listings, missing routes, missing dosage forms, missing active ingredients, and incomplete hospital ratings.

Validation outputs include:

* `fact_data_quality_issue_hospital.csv`
* `fact_data_quality_issue_medication.csv`
* `fact_data_quality_issue_standards.csv`

### 5. DuckDB Analytics Layer

DuckDB is used as the local analytical warehouse. The database contains dimension tables, a combined data quality issue fact table, and SQL reporting views for Power BI.

The database file is:

* `outputs/medication_quality.duckdb`

### 6. Power BI Export

Curated DuckDB tables and views are exported as CSVs for Power BI.

The export folder is:

* `outputs/powerbi_exports/`

## Power BI Dashboard Pages

The final Power BI dashboard contains four pages that move from medication standards monitoring to hospital quality reporting, data quality validation, and improvement opportunity prioritization.

### Page 1: Medication Standards Overview

Shows medication standards KPIs, active standards, review queue volume, RxNorm completeness, standards by clinical category, review queue rate, and a medication standards review table.

![Medication Standards Overview](powerbi/screenshots/01_medication_standards_overview.png)

### Page 2: Hospital Quality Overview

Shows CMS hospital coverage, rating completeness, average overall rating, top states by hospital count, hospital count versus average rating, and state level hospital quality summaries.

![Hospital Quality Overview](powerbi/screenshots/02_hospital_quality_overview.png)

### Page 3: Data Quality Monitoring

Shows validation issue volume, checks with issues, monitored domains, issue count by domain, issue count by severity, issue count by type, and validation rule details.

![Data Quality Monitoring](powerbi/screenshots/03_data_quality_monitoring.png)

### Page 4: Improvement Opportunities

Shows prioritized review opportunities for medication standards, missing RxNorm mappings, inactive listings, low hospital rating completeness states, medication product mix, and action lists.

![Improvement Opportunities](powerbi/screenshots/04_improvement_opportunities.png)


## Key Results

* Built a medication standards table with 750 synthetic standards
* Identified 250 medication standards requiring review
* Measured 70.8 percent RxNorm completeness
* Validated 5,432 CMS hospital records
* Profiled 2,988 FDA NDC medication product records
* Created a combined data quality issue fact table across 3 data domains
* Built 4 Power BI dashboard pages for operational and quality reporting

## How to Run This Project

### 1. Clone the repository

```bash
git clone <repository-url>
cd medication_quality_analytics
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the pipeline

```bash
python src/ingest_cms_hospitals.py
python src/validate_hospital_data.py
python src/ingest_ndc_products.py
python src/validate_medication_data.py
python src/create_synthetic_standards.py
python src/validate_medication_standards.py
python src/build_database.py
python src/export_powerbi_tables.py
```

### 5. Open the Power BI dashboard

Open:

```text
powerbi/Medication_Quality_Analytics_Dashboard.pbix
```

<!-- ## Skills Demonstrated

* Healthcare data analytics
* Medication reference data modeling
* Data quality validation
* SQL dimensional modeling
* KPI development
* Python data pipelines
* DuckDB analytics
* Power BI dashboarding
* Operational reporting
* Business and stakeholder focused documentation -->

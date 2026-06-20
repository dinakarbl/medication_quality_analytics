# Validation Rules

## Overview

This document describes the data quality validation rules used in the project.

The validation layer is designed to identify completeness, consistency, traceability, and review queue issues across hospital data, FDA NDC medication product data, and synthetic medication standards.

Validation results are written to CSV files and combined into a DuckDB fact table called `fact_data_quality_issue`.

## Validation Output Columns

Each validation result includes:

| Column            | Description                             |
| ----------------- | --------------------------------------- |
| check_id          | Unique validation check identifier      |
| table_name        | Table being validated                   |
| column_name       | Column being checked                    |
| issue_type        | Type of issue detected                  |
| severity          | Issue severity                          |
| issue_count       | Number of affected records              |
| issue_description | Plain language explanation of the issue |

## Severity Levels

| Severity | Meaning                                                               |
| -------- | --------------------------------------------------------------------- |
| high     | Issue may break joins, reporting logic, or key identifiers            |
| medium   | Issue may reduce usefulness, completeness, or confidence in reporting |
| low      | Issue should be monitored but may be expected in public source data   |

## Hospital Data Validation Rules

Hospital validation is performed on `dim_hospital`.

| Check ID | Column             | Issue Type     | Severity | Description                                                                           |
| -------- | ------------------ | -------------- | -------- | ------------------------------------------------------------------------------------- |
| HOSP_001 | hospital_id        | missing_value  | high     | Hospital records with missing hospital IDs cannot be joined to quality measure tables |
| HOSP_002 | hospital_id        | duplicate_key  | high     | Duplicate hospital IDs can cause incorrect joins and inflated KPI counts              |
| HOSP_003 | hospital_name      | missing_value  | medium   | Missing hospital names make report labels unclear                                     |
| HOSP_004 | state              | invalid_format | medium   | State should use a two letter state abbreviation                                      |
| HOSP_005 | zip_code           | invalid_format | low      | ZIP code should be stored as a five digit string                                      |
| HOSP_006 | overall_rating     | missing_value  | low      | Overall rating is missing or unavailable                                              |
| HOSP_007 | overall_rating     | invalid_range  | high     | Overall rating should be between 1 and 5                                              |
| HOSP_008 | emergency_services | invalid_value  | medium   | Emergency services should be Yes, No, or blank                                        |

## Medication Product Validation Rules

Medication product validation is performed on `dim_medication_product`.

| Check ID | Column                  | Issue Type       | Severity | Description                                                                          |
| -------- | ----------------------- | ---------------- | -------- | ------------------------------------------------------------------------------------ |
| MED_001  | product_ndc             | missing_value    | high     | Medication product records need product NDC identifiers                              |
| MED_002  | product_ndc             | duplicate_key    | high     | Duplicate product NDC values can inflate product counts                              |
| MED_003  | product_ndc             | invalid_format   | medium   | Product NDC should usually follow labeler product format                             |
| MED_004  | product_id              | missing_value    | medium   | Missing product IDs reduce traceability to source FDA records                        |
| MED_005  | brand_name_generic_name | missing_value    | medium   | Medication records should have at least a brand or generic name                      |
| MED_006  | labeler_name            | missing_value    | low      | Missing labeler names reduce grouping usefulness                                     |
| MED_007  | dosage_form             | missing_value    | medium   | Missing dosage form can make medication standards incomplete                         |
| MED_008  | route                   | missing_value    | medium   | Missing route can make medication standards incomplete                               |
| MED_009  | rxcui                   | missing_value    | medium   | Missing RxCUI means the product lacks a normalized RxNorm mapping in the source data |
| MED_010  | active_ingredient_names | missing_value    | medium   | Missing active ingredients reduce clinical usefulness                                |
| MED_011  | is_active_listing       | invalid_value    | high     | Active listing flag should be True, False, or blank                                  |
| MED_012  | is_active_listing       | inactive_listing | low      | Inactive or expired listings should be reviewed before use                           |
| MED_013  | listing_expiration_date | missing_value    | low      | Missing expiration dates make active status harder to determine                      |

## Medication Standards Validation Rules

Medication standards validation is performed on `dim_medication_standard`.

| Check ID | Column                   | Issue Type          | Severity | Description                                                         |
| -------- | ------------------------ | ------------------- | -------- | ------------------------------------------------------------------- |
| STD_001  | standard_id              | missing_value       | high     | Medication standards require reliable standard IDs                  |
| STD_002  | standard_id              | duplicate_key       | high     | Duplicate standard IDs can cause incorrect joins                    |
| STD_003  | product_ndc              | missing_value       | high     | Missing product NDC prevents traceability to source product         |
| STD_004  | product_ndc              | duplicate_reference | medium   | Duplicate product NDCs should be reviewed                           |
| STD_005  | rxnorm_concept_id        | missing_value       | medium   | Missing RxNorm concept IDs should be reviewed                       |
| STD_006  | standard_medication_name | missing_value       | high     | Medication standards need readable names                            |
| STD_007  | active_ingredient        | missing_value       | medium   | Missing active ingredient reduces usefulness                        |
| STD_008  | preferred_dose_form      | missing_value       | medium   | Missing dose form makes a standard incomplete                       |
| STD_009  | preferred_route          | missing_value       | medium   | Missing route makes a standard incomplete                           |
| STD_010  | standard_status          | invalid_value       | high     | Status should be Active Standard, Needs Review, or Inactive Listing |
| STD_011  | requires_review          | invalid_value       | high     | Review flag should be Yes or No                                     |
| STD_012  | requires_review          | inconsistent_value  | high     | Review flag and review reason should agree                          |
| STD_013  | standard_status          | inconsistent_value  | high     | Standard status should align with review flag                       |
| STD_014  | source_note              | missing_disclosure  | high     | Source note should disclose synthetic medication standards          |
| STD_015  | effective_start_date     | invalid_date        | medium   | Effective start date should be valid                                |

## Actual Validation Results From Current Run

The current pipeline produced the following validation issue summary:

| Domain              | Main Issue                       | Issue Count |
| ------------------- | -------------------------------- | ----------: |
| Hospital            | Missing overall ratings          |       2,250 |
| Medication Product  | Missing RxCUI mappings           |         861 |
| Medication Product  | Missing route                    |          48 |
| Medication Product  | Missing active ingredient names  |          61 |
| Medication Product  | Inactive listings                |          77 |
| Medication Product  | Missing listing expiration dates |          77 |
| Medication Standard | Missing RxNorm concept IDs       |         219 |
| Medication Standard | Missing active ingredient        |          18 |
| Medication Standard | Missing preferred route          |          14 |

## Interpretation

The validation results do not mean that the public source data is incorrect. They identify records that need additional review before being used in a medication standards data product or dashboard.

Examples:

* Missing RxCUI mappings indicate medication products that may need terminology mapping review.
* Inactive listings indicate products that may not be appropriate for active standards.
* Missing route or dose form values indicate incomplete medication reference attributes.
* Missing CMS hospital ratings indicate incomplete public quality reporting coverage.

## How Validation Supports the Dashboard

Validation results are used in the Power BI dashboard to show:

* Total quality issues
* Checks with issues
* Domains monitored
* Issue count by domain
* Issue count by severity
* Issue count by issue type
* Validation rule details
* Improvement opportunities

# Data Dictionary

## Overview

This document describes the main datasets, tables, and fields used in the Medication Standards & Hospital Quality Analytics Data Product.

## Source Tables

## `dim_hospital`

Cleaned hospital provider dimension created from public CMS hospital provider data.

| Column             | Description                                            |
| ------------------ | ------------------------------------------------------ |
| hospital_id        | CMS facility identifier for the hospital               |
| hospital_name      | Hospital name                                          |
| address            | Hospital street address                                |
| city               | Hospital city                                          |
| state              | Two letter state or territory abbreviation             |
| zip_code           | Hospital ZIP code                                      |
| county             | County or parish name                                  |
| phone_number       | Hospital phone number                                  |
| hospital_type      | Hospital type such as acute care or critical access    |
| hospital_ownership | Ownership category                                     |
| emergency_services | Indicates whether emergency services are available     |
| birthing_friendly  | CMS birthing friendly designation value when available |
| overall_rating     | CMS hospital overall rating, numeric when available    |

## `dim_medication_product`

Cleaned medication product dimension created from public FDA NDC product records.

| Column                      | Description                                                           |
| --------------------------- | --------------------------------------------------------------------- |
| product_ndc                 | FDA product NDC identifier                                            |
| product_id                  | FDA product identifier                                                |
| brand_name                  | Brand name of the medication product                                  |
| generic_name                | Generic name of the medication product                                |
| labeler_name                | Labeler associated with the product                                   |
| manufacturer_name           | Manufacturer name from the openFDA field                              |
| product_type                | Product type such as human prescription drug or human OTC drug        |
| marketing_category          | FDA marketing category                                                |
| dosage_form                 | Dosage form of the product                                            |
| route                       | Route of administration                                               |
| finished                    | Indicates whether the product is a finished drug product              |
| marketing_start_date        | Marketing start date from FDA NDC data                                |
| listing_expiration_date     | Listing expiration date from FDA NDC data                             |
| application_number          | FDA application number when available                                 |
| rxcui                       | RxNorm concept identifier values when available                       |
| active_ingredient_names     | Active ingredient names from the FDA NDC record                       |
| active_ingredient_strengths | Active ingredient strengths from the FDA NDC record                   |
| listing_expiration_dt       | Parsed listing expiration date                                        |
| is_active_listing           | Indicates whether the listing appears active based on expiration date |

## `dim_medication_standard`

Synthetic medication standards table created from FDA NDC records for portfolio analytics only.

| Column                   | Description                                                                    |
| ------------------------ | ------------------------------------------------------------------------------ |
| standard_id              | Synthetic unique medication standard identifier                                |
| product_ndc              | Source FDA product NDC                                                         |
| rxnorm_concept_id        | Primary RxNorm concept identifier when available                               |
| standard_medication_name | Standardized display name for reporting                                        |
| brand_name               | Brand name from source product record                                          |
| generic_name             | Generic name from source product record                                        |
| active_ingredient        | Primary active ingredient                                                      |
| preferred_dose_form      | Preferred dose form for the synthetic standard                                 |
| preferred_route          | Preferred route for the synthetic standard                                     |
| product_type             | Source FDA product type                                                        |
| marketing_category       | Source FDA marketing category                                                  |
| formulary_group          | Portfolio reporting group such as Prescription, OTC, Vaccine, or Specialty     |
| clinical_category        | Simple dashboard grouping based on medication name or ingredient keywords      |
| standard_status          | Active Standard, Needs Review, or Inactive Listing                             |
| requires_review          | Yes or No flag indicating whether the standard requires review                 |
| review_reason            | Explanation of why the standard requires review                                |
| source_system            | Indicates synthetic medication standards source                                |
| source_note              | Disclosure that the table is synthetic and created from public FDA NDC records |
| effective_start_date     | Synthetic effective start date                                                 |
| effective_end_date       | Synthetic effective end date, blank when active                                |

## `fact_data_quality_issue`

Combined data quality issue fact table created from hospital, medication product, and medication standards validation outputs.

| Column              | Description                                                    |
| ------------------- | -------------------------------------------------------------- |
| data_domain         | Domain being validated, such as Hospital or Medication Product |
| validation_run_date | Date the validation result was generated                       |
| check_id            | Unique validation rule identifier                              |
| table_name          | Table where the issue was detected                             |
| column_name         | Column associated with the issue                               |
| issue_type          | Type of issue, such as missing_value or inactive_listing       |
| severity            | Severity level assigned to the issue                           |
| issue_count         | Number of records affected by the validation issue             |
| issue_description   | Plain language explanation of the issue                        |

## Power BI Reporting Views

## `vw_medication_standard_kpis`

Single row KPI view for medication standards.

| Column                     | Description                                    |
| -------------------------- | ---------------------------------------------- |
| total_standards            | Total number of synthetic medication standards |
| active_standards           | Count of active medication standards           |
| needs_review_standards     | Count of standards needing review              |
| inactive_listing_standards | Count of standards tied to inactive listings   |
| review_queue_count         | Count of standards requiring review            |
| review_queue_rate_pct      | Percent of standards requiring review          |
| standards_with_rxnorm      | Count of standards with RxNorm concept IDs     |
| rxnorm_completeness_pct    | Percent of standards with RxNorm concept IDs   |

## `vw_medication_review_queue`

Detailed view of medication standards requiring review.

| Column                   | Description                              |
| ------------------------ | ---------------------------------------- |
| standard_id              | Synthetic medication standard identifier |
| product_ndc              | Source FDA product NDC                   |
| standard_medication_name | Medication standard display name         |
| formulary_group          | Reporting group                          |
| clinical_category        | Clinical grouping                        |
| standard_status          | Review status                            |
| requires_review          | Review flag                              |
| review_reason            | Reason the standard requires review      |
| rxnorm_concept_id        | RxNorm concept identifier when available |
| preferred_dose_form      | Preferred dose form                      |
| preferred_route          | Preferred route                          |

## `vw_medication_standards_by_category`

Aggregated medication standards by clinical category and formulary group.

| Column                     | Description                             |
| -------------------------- | --------------------------------------- |
| clinical_category          | Medication clinical category            |
| formulary_group            | Medication reporting group              |
| total_standards            | Total standards in the group            |
| standards_requiring_review | Standards requiring review in the group |
| review_rate_pct            | Percent of standards requiring review   |

## `vw_hospital_overview_kpis`

Single row KPI view for CMS hospital data.

| Column                            | Description                                      |
| --------------------------------- | ------------------------------------------------ |
| total_hospitals                   | Total hospitals in the CMS provider data         |
| states_represented                | Count of states or territories represented       |
| hospitals_with_rating             | Count of hospitals with available overall rating |
| avg_overall_rating                | Average CMS overall rating                       |
| rating_completeness_pct           | Percent of hospitals with overall ratings        |
| hospitals_with_emergency_services | Count of hospitals with emergency services       |

## `vw_hospital_by_state`

State level hospital summary.

| Column                            | Description                                |
| --------------------------------- | ------------------------------------------ |
| state                             | State or territory abbreviation            |
| hospital_count                    | Count of hospitals in the state            |
| avg_overall_rating                | Average CMS overall rating in the state    |
| hospitals_missing_rating          | Count of hospitals missing overall rating  |
| hospitals_with_emergency_services | Count of hospitals with emergency services |

## `vw_data_quality_summary`

Aggregated data quality issue summary.

| Column             | Description                            |
| ------------------ | -------------------------------------- |
| data_domain        | Data domain being validated            |
| table_name         | Validated table                        |
| severity           | Issue severity                         |
| checks_with_issues | Number of validation rules with issues |
| total_issue_count  | Total number of affected records       |

## `vw_data_quality_issue_detail`

Detailed validation rule result view.

| Column              | Description                         |
| ------------------- | ----------------------------------- |
| data_domain         | Data domain being validated         |
| validation_run_date | Date of validation run              |
| check_id            | Validation rule identifier          |
| table_name          | Validated table                     |
| column_name         | Affected column                     |
| issue_type          | Type of issue                       |
| severity            | Severity level                      |
| issue_count         | Number of affected records          |
| issue_description   | Plain language description of issue |

# Business Requirements

## Project Name

Medication Standards & Hospital Quality Analytics Data Product

## Purpose

This project simulates a healthcare analytics workflow for maintaining a medication standards data product, monitoring data quality, and reporting operational quality indicators through a Power BI dashboard.

The goal is to demonstrate how public healthcare data can be ingested, cleaned, validated, modeled, and presented for stakeholder review.

## Business Context

Healthcare organizations rely on accurate medication reference data and quality reporting to support operational decision making. Medication product records may contain missing RxNorm mappings, incomplete route or dosage form information, inactive product listings, or unapproved marketing categories. Hospital quality data may also contain incomplete ratings or missing measure values.

This project creates an analytics pipeline that identifies these gaps and converts them into clear dashboard views for review and prioritization.

## Stakeholders

Potential stakeholders for this type of analytics product include:

* Pharmacy operations teams
* Clinical informatics teams
* Data analysts
* Data quality teams
* Product owners
* Hospital operations leaders
* Business intelligence teams

## Business Objectives

The project is designed to support the following objectives:

1. Create a central medication standards reference table using public FDA NDC medication product data.
2. Track medication standards that are active, inactive, or require review.
3. Measure RxNorm completeness across medication standards.
4. Identify medication records with missing route, dosage form, active ingredient, or RxNorm mappings.
5. Profile CMS hospital provider quality data.
6. Track hospital rating completeness and state level hospital quality indicators.
7. Combine validation outputs into a data quality monitoring layer.
8. Present findings through Power BI dashboards for stakeholder friendly reporting.

## Key Questions

The dashboard answers the following questions:

* How many medication standards are active?
* How many medication standards require review?
* What percentage of medication standards have RxNorm mappings?
* What are the main reasons medication standards require review?
* Which medication product types are most common in the FDA NDC sample?
* How many hospitals are represented in the CMS provider data?
* What is the average CMS hospital overall rating?
* Which states have the most hospitals?
* Which states have lower hospital rating completeness?
* Which data domains have the highest number of validation issues?
* Which validation rules should be prioritized for follow up?

## Scope

### In Scope

* Public CMS hospital provider data
* Public FDA NDC medication product data
* Synthetic medication standards generated from FDA NDC records
* Python based ingestion, cleaning, and validation
* DuckDB dimensional modeling and reporting views
* Power BI dashboard development
* Data quality monitoring and improvement opportunity reporting

### Out of Scope

* Real patient data
* Real EHR data
* Real HCA Healthcare data
* Real pharmacy order data
* Protected health information
* Clinical decision support
* Medication prescribing recommendations
* Production deployment

## Success Criteria

The project is successful if it produces:

* A repeatable Python data pipeline
* Clean processed datasets
* A synthetic medication standards table with clear disclosure
* Data validation outputs for hospital and medication data
* A DuckDB analytical database
* Power BI ready exports
* A 4 page Power BI dashboard
* GitHub documentation explaining the project, data sources, pipeline, and limitations

## Dashboard Pages

### Medication Standards Overview

Provides a high level view of medication standards, active records, review queue volume, RxNorm completeness, clinical categories, and standards requiring review.

### Hospital Quality Overview

Provides hospital coverage, rating completeness, average rating, hospital count by state, hospital count versus average rating, and state level summary details.

### Data Quality Monitoring

Provides validation issue counts, severity breakdown, issue count by domain, issue count by type, and validation rule details.

### Improvement Opportunities

Highlights prioritized opportunities such as missing RxNorm mappings, inactive listings, medication standards requiring review, and states with low hospital rating completeness.

## Data Assumptions

* FDA NDC product records are treated as public medication product reference data.
* RxCUI values from the FDA NDC API are used as available source mappings to RxNorm concepts.
* Medication standards are synthetic and created for portfolio analytics only.
* CMS hospital overall ratings may be missing for some hospitals.
* Missing values are treated as data quality monitoring opportunities, not necessarily source data errors.

## Limitations

* The medication standards table is synthetic and not a real formulary.
* The project does not include patient level medication usage, prescribing, dispensing, or administration data.
* The project does not measure real clinical outcomes related to medication use.
* Some medication categories are assigned using simple keyword based logic for dashboard grouping.
* CMS hospital ratings are public summary indicators and do not represent full hospital performance.

# Data Cleaning & Reporting Automation

An automated Python pipeline that cleans messy raw data (missing values, duplicates, inconsistent formatting) and generates a polished summary report — no manual spreadsheet work required.

## Overview

Raw data exports are almost never clean: inconsistent casing, mixed date formats, duplicate rows, missing fields, and invalid values are the norm. This project builds a **reusable, auditable cleaning pipeline** that automatically detects and fixes these issues, logs every change it makes, and feeds directly into an **automated reporting script** that turns the results into a shareable document — closing the loop from raw data to finished report with no manual steps in between.

## Features

- **Reusable Cleaning Pipeline** (`clean_pipeline.py`) — a configurable `DataCleaningPipeline` class that:
  - Removes exact duplicate rows
  - Standardizes inconsistent text (casing, whitespace) across categorical fields
  - Parses and normalizes mixed date formats
  - Flags and corrects invalid numeric values (e.g. negative quantities, implausible ages)
  - Validates email address formats
  - Imputes missing values using column-appropriate strategies (median, mode, or constant)
  - **Logs every action** to a structured JSON file for full auditability
- **Automated Visualization** (`visualize.py`) — generates before/after data-quality charts and post-cleaning business summary charts directly from the pipeline's output
- **Automated Reporting** (`generate_report.js`) — reads the pipeline's JSON log and summary files and renders them into a formatted Word report; the tables and narrative are populated dynamically, not hand-written

## Results (on the demo dataset)

| Metric | Value |
|---|---|
| Original rows | 518 |
| Duplicate rows removed | 18 |
| Final rows | 500 |
| Missing data before cleaning | 2.07% of all cells |
| Missing data after cleaning | 0% |
| Region field variants consolidated | 20 → 5 |
| Channel field variants consolidated | 12 → 5 |

## File Structure

| File / Folder | Description |
|---|---|
| `Data_Cleaning_Automation_Report.docx` | Auto-generated report summarizing the cleaning run, with charts |
| `generate_messy_data.py` | Creates a realistic messy sample dataset for demonstration |
| `clean_pipeline.py` | The reusable cleaning pipeline (run this on any raw CSV) |
| `visualize.py` | Generates before/after and business summary charts |
| `generate_report.js` | Reads the pipeline's log/summary JSON and builds the Word report |
| `data/` | Raw dataset, cleaned dataset, and the JSON cleaning log/summary |
| `charts/` | All generated visualization images |

## How to Run

```bash
pip install pandas numpy matplotlib
npm install docx

python generate_messy_data.py                          # creates raw_sales_data.csv (demo only)
python clean_pipeline.py raw_sales_data.csv cleaned_sales_data.csv   # runs the cleaning pipeline
python visualize.py                                     # generates all charts
node generate_report.js                                 # builds the automated report
```

To use on your own data, point `clean_pipeline.py` at your CSV (adjust the column names in the `run_pipeline()` config to match your fields) and re-run the same three commands — the report will regenerate automatically from the new results.

## Tech Stack

- **pandas / NumPy** — data cleaning and validation logic
- **Regular expressions** — email format validation
- **Matplotlib** — automated chart generation
- **JSON** — structured, machine-readable cleaning logs
- **docx (Node.js)** — automated report document generation

## Learning Outcomes

This project demonstrates:
- Designing a reusable, configurable data cleaning pipeline rather than one-off cleaning scripts
- Common data quality issues and appropriate remediation strategies for each
- Building an auditable log of automated data transformations
- Automating the "last mile" of analytics — turning pipeline output directly into a shareable report

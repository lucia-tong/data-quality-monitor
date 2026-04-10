# Data Quality Monitor

A Python-based utility designed to scan datasets for quality issues and automatically generate comprehensive reports featuring key metrics and visual analytics.

## Key Features

* Null Detection: Identifies missing values per column and calculates their total percentage.
* Duplicate Tracking: Detects redundant rows based on unique identifiers (e.g., customer_id).
* Outlier Identification: Pinpoints statistical anomalies in numerical columns using the IQR (Interquartile Range) method.
* Validation Suite: Verifies date formats, email structures, and categorical consistency.
* Quality Scoring: Evaluates the dataset across 5 quality dimensions on a scale of 0–100.
* Automated Reporting: Generates 4 analytical charts and exports an Excel file with each identified issue isolated in its own dedicated tab.

## Project Structure

```
data-quality-monitor/
├── run.py             # script principal
├── pipeline.py        # lógica del reporte y métricas
├── generate_data.py   # generación de datos de prueba
└── requirements.txt
```

## Installation & Usage

```bash
pip install -r requirements.txt
python run.py
```
Note: If data/customers_raw.csv is not found, the script will automatically generate a sample dataset for testing.

## Calculated Metrics

* Completeness: Percentage of non-null values relative to the total record count.
* Uniqueness: Percentage of rows without duplicates based on customer_id.
* Validity: Statistical outlier detection for MRR (using the IQR 3σ method).
* Date Integrity: Identification of rows with formats differing from YYYY-MM-DD or containing future dates.
* Email Format: Validation of email strings using regular expressions (regex).

## Tech Stack

Python · Pandas · Numpy · Matplotlib · Openpyxl

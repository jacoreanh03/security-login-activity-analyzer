# Automated ETL & Data Quality Pipeline

Python/SQLite ETL demo validating transaction records, loading accepted rows, and quarantining rejected rows with explicit audit reasons.

## Features
- Required-field, numeric, positive-amount, duplicate-ID, and account-reference checks
- SQLite primary/foreign keys and composite account/date index
- Audit table stores rejected payloads and reasons
- 12 unit tests; GitHub Actions configured for Python 3.10, 3.11, and 3.12

## Run
```bash
python -m unittest discover -s automated-etl-data-quality-pipeline/tests -v
python automated-etl-data-quality-pipeline/src/etl_pipeline.py
```
Uses synthetic data and is not a production banking system.

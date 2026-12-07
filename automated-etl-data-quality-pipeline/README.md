# Automated ETL & Data Quality Pipeline

Python/SQLite ETL demo validating transaction records, loading accepted rows, and quarantining rejected rows with explicit audit reasons.

## Features
- Required-field, numeric, positive-amount, duplicate-ID, and account-reference checks
- Whitespace normalization and currency standardization
- SQLite primary/foreign keys and composite account/date index
- Audit table stores original rejected payloads, reasons, and timestamps
- **28 distinct unit tests** covering boundaries, duplicates, referential checks, CSV ingestion, audit logging, and batch processing
- GitHub Actions matrix configured for Python 3.10, 3.11, and 3.12

## Run
From the repository root:
```bash
python -m unittest discover -s automated-etl-data-quality-pipeline/tests -v
python automated-etl-data-quality-pipeline/src/etl_pipeline.py
```

The suite contains 28 test methods. Batch performance coverage checks processing of 500 synthetic records and validates the reported timing field without imposing a machine-dependent speed threshold.

Uses synthetic data and is not a production banking system.

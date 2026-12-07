# Automated ETL & Data Quality Pipeline

A Python and SQLite ETL project that reads transaction records from CSV, validates each record, loads accepted transactions into a relational database, and quarantines rejected records with an auditable reason.

The project demonstrates practical data engineering concepts: data ingestion, validation rules, relational integrity, error handling, audit logging, automated testing, and continuous integration.

## Project Overview

**ETL workflow**

1. **Extract** transaction rows from a CSV file using Python's CSV tools.
2. **Transform** values by trimming whitespace, validating required fields and amounts, checking duplicate transaction IDs and account references, and standardizing currency codes.
3. **Load** valid records into SQLite while writing rejected records to an audit table with the original payload, rejection reason, and timestamp.

## Key Features

- CSV ingestion with Python
- Required-field and numeric amount validation
- Rejects zero or negative transaction amounts
- Duplicate transaction ID detection
- Account-reference validation before loading
- Currency-code normalization
- SQLite relational schema with primary keys, foreign keys, and a positive-amount constraint
- Composite index on transaction account and creation date
- Rejected-row quarantine with raw payloads, reason codes, and timestamps
- Batch processing summary with loaded count, quarantined count, and elapsed time
- **28 unit tests** covering validation, data loading, rejection handling, audit records, CSV processing, and batch behavior

## Technology Stack

- **Language:** Python
- **Database:** SQLite
- **Testing:** Python `unittest`
- **Data format:** CSV
- **CI/CD:** GitHub Actions

The pipeline uses Python's standard library; no third-party package installation is required.

## Repository Structure

```text
automated-etl-data-quality-pipeline/
├── data/
│   └── transactions.csv
├── src/
│   └── etl_pipeline.py
├── tests/
│   └── test_etl_pipeline.py
└── README.md
```

## Getting Started

### Requirements

- Python 3.10 or newer
- Git

### Run the pipeline

Clone the repository and move into the project folder:

```bash
git clone https://github.com/jacoreanh03/security-login-activity-analyzer.git
cd security-login-activity-analyzer
python automated-etl-data-quality-pipeline/src/etl_pipeline.py
```

The script creates/opens the SQLite database at `automated-etl-data-quality-pipeline/data/pipeline.db`, seeds a sample customer and account, processes the sample CSV, and prints a summary containing the number of loaded and quarantined rows and elapsed time.

### Run the unit tests

From the repository root:

```bash
python -m unittest discover -s automated-etl-data-quality-pipeline/tests -v
```

The suite contains **28 test methods**. It checks validation rules and pipeline behavior, including batch processing of synthetic records. The performance-related test validates the reported timing field without relying on a machine-specific speed threshold.

## Database Design

The SQLite schema contains four tables:

| Table | Purpose |
|---|---|
| `customers` | Stores customer records and account ownership context |
| `accounts` | Associates accounts with customers |
| `transactions` | Stores accepted, validated transaction records |
| `audit_errors` | Preserves rejected input payloads, rejection reasons, and timestamps |

Primary keys and foreign keys help enforce relationships. The transaction table also enforces positive amounts, and an index supports account/date-oriented transaction queries.

## Data Quality Rules

| Validation | Result when a record fails |
|---|---|
| Required transaction fields | Quarantined as `MISSING_REQUIRED_FIELD` |
| Numeric amount | Quarantined as `INVALID_NUMERIC_AMOUNT` |
| Amount greater than zero | Quarantined as `NON_POSITIVE_AMOUNT` |
| Unique transaction ID | Quarantined as `DUPLICATE_TRANSACTION_ID` |
| Known account reference | Quarantined as `UNKNOWN_ACCOUNT` |

Accepted records are inserted into the transactions table. Rejected records are written to the audit_errors table rather than silently discarded.

## Continuous Integration

The repository's GitHub Actions workflow is configured to run the project test suites on Python **3.10, 3.11, and 3.12** for pushes and pull requests. Check the repository's Actions tab for the latest run status:

[View GitHub Actions](https://github.com/jacoreanh03/security-login-activity-analyzer/actions)

## Scope

This is an educational portfolio project using sample, synthetic transaction data. It is not a production banking system and does not process real customer or financial information.

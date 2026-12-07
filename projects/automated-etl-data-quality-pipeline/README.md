# Automated ETL & Data Quality Validation Pipeline

A Python and SQLite portfolio project that ingests customer and transaction CSV files, validates records, loads clean transactions into a relational database, and quarantines records that fail data-quality checks.

## What it demonstrates

- **ETL:** CSV extraction, normalization, validation, and SQLite loading
- **Data quality:** Required-field checks, numeric and non-negative amount checks, duplicate transaction detection, and customer referential-integrity checks
- **Relational design:** Separate customer, transaction, and data-quality issue tables with primary/foreign keys and indexes
- **Test engineering:** Automated unit tests for valid, invalid, duplicate, missing, and boundary-value inputs
- **Reproducibility:** A deterministic synthetic-data benchmark and GitHub Actions test workflow

## Project layout

```text
automated-etl-data-quality-pipeline/
├── data/
│   ├── customers.csv
│   └── transactions.csv
├── src/
│   ├── etl_pipeline.py
│   └── benchmark.py
└── tests/
    └── test_etl_pipeline.py
```

## Run locally

Requires Python 3.10+ and uses only the Python standard library.

From this directory:

```bash
python -m src.etl_pipeline
```

The default run reads `data/customers.csv` and `data/transactions.csv`, creates `output/analytics.db`, writes `output/quarantine.csv`, and prints a JSON summary.

To run the automated tests:

```bash
python -m unittest discover -s tests -v
```

To benchmark a generated dataset (default 50,000 transactions):

```bash
python src/benchmark.py --records 50000
```

The benchmark prints the measured elapsed time on the machine where it is run. Runtime varies by environment; no fixed throughput claim is assumed.

## Data handling

All included records are synthetic examples. Do not use real customer or financial information in this demo.

## Current validation rules

A transaction is quarantined when it has a missing transaction ID or customer ID, a duplicate transaction ID in the input file, an unknown customer, a non-numeric or negative amount, a missing currency, or a missing timestamp. Valid rows are loaded into SQLite, and issue-level details are written to both the database and quarantine CSV.

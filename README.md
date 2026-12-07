# Ja’Corean Henderson | Software Testing & Data Analytics Portfolio

A collection of three hands-on projects demonstrating Python development, authentication-log analysis, ETL workflows, relational database design, SQL analytics, automated testing, and continuous integration.

## Featured Projects

### 1. Security Login Activity Analyzer
A Python command-line analysis module that parses supported authentication log records, summarizes successful and failed login events by source IP, identifies IP addresses that meet a configurable failed-login threshold, and exports findings to CSV.

- Parses a simple timestamp/IP/status format and standard SSH authentication messages.
- Recognizes failed logins, accepted logins, and failed attempts for invalid users.
- Validates IPv4 addresses and counts malformed or unsupported lines.
- Supports configurable thresholds and deterministic sorting of flagged IP addresses.
- Scans one log file or recursively scans `.log` files in a directory.
- Exports flagged IP addresses and failed-attempt counts to CSV.
- **27 unit tests** cover parsing, thresholds, aggregation, malformed records, recursive scanning, and report output.

**Run from the repository root:**

```bash
python -m unittest discover -s tests -v
```

The analyzer is a portfolio demonstration. It does not block IP addresses, connect to a live security system, or replace a production SIEM or intrusion-detection platform.

### 2. Automated ETL & Data Quality Pipeline
A Python and SQLite pipeline that ingests transaction records from CSV, validates records, loads accepted rows into a relational database, and quarantines rejected records with auditable reason codes.

- Required-field, numeric amount, positive amount, duplicate ID, and account-reference checks.
- Currency normalization and whitespace cleanup.
- SQLite primary keys, foreign keys, constraints, and an account/date index.
- Rejected-row audit records with original payloads, reason codes, and timestamps.
- **28 unit tests** for validation, ingestion, quarantine, audit records, and batch processing.

[Open the ETL project README](./automated-etl-data-quality-pipeline/README.md)

### 3. Cloud Banking & Financial Metrics Dashboard
A SQL/SQLite analytics model for department-level quarterly budget monitoring.

- Relational schema for departments, quarterly budgets, and financial transactions.
- Integrity queries for invalid department references, duplicate ledger IDs, and invalid budgets.
- KPI view aggregating actual spend before joining to budget data.
- Budget variance, percentage variance, and risk classification.
- **5 SQL integration tests** covering aggregation, variance, risk indicators, and integrity checks.

[Open the dashboard project README](./cloud-banking-financial-metrics-dashboard/README.md)

## Run All Test Suites

Run these commands from the repository root:

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s automated-etl-data-quality-pipeline/tests -v
python -m unittest discover -s cloud-banking-financial-metrics-dashboard/tests -v
```

## Continuous Integration

GitHub Actions is configured to run the project test suites for Python **3.10, 3.11, and 3.12** on pushes and pull requests.

[View workflow runs](https://github.com/jacoreanh03/security-login-activity-analyzer/actions)

## Technology Stack

Python, SQL, SQLite, CSV, Python `unittest`, Git, and GitHub Actions.

## Data & Project Scope

All sample records are synthetic and intended for learning and portfolio demonstration. These projects are not production banking, financial, or security systems.

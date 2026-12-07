# Ja’Corean Henderson | Software Testing & Data Analytics Portfolio

Three hands-on projects demonstrating Python development, automated testing, data validation, SQL, and technical analysis.

## Projects
- **[Automated ETL & Data Quality Pipeline](./automated-etl-data-quality-pipeline/)** — Python + SQLite validation pipeline with audit quarantine and **28 unit tests**.
- **[Security Login Activity Analyzer](./)** — Python CLI supporting SSH-style authentication records, configurable failed-login thresholds, recursive scanning, CSV reporting, and **27 unit tests**.
- **[Cloud Banking & Financial Metrics Dashboard](./cloud-banking-financial-metrics-dashboard/)** — SQLite schema, integrity checks, budget variance calculations, KPI view, and SQL integration tests.

## Run tests
From the repository root:
```bash
python -m unittest discover -s tests -v
python -m unittest discover -s automated-etl-data-quality-pipeline/tests -v
python -m unittest discover -s cloud-banking-financial-metrics-dashboard/tests -v
```

GitHub Actions runs the test suites on pushes and pull requests using Python 3.10, 3.11, and 3.12.

All datasets are synthetic and intended for portfolio demonstration. These are not production banking or security systems.

## Technologies
Python, SQL, SQLite, unittest, CSV, Git, GitHub Actions, Power BI/Tableau data modeling.

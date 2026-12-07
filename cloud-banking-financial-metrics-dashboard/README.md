# Cloud Banking & Financial Metrics Dashboard

A SQL and SQLite analytics project that models quarterly department budgets and financial transactions, checks data integrity, and produces a department-level KPI summary for reporting in a BI tool such as Power BI or Tableau.

## Project Goals

- Organize department, budget, and transaction data in a relational schema.
- Validate key relationships and identify potential data-quality issues.
- Compare actual spending with quarterly budgets.
- Calculate dollar and percentage variances.
- Classify departments using straightforward budget-risk indicators.

## Technology

- **Database:** SQLite
- **Query language:** SQL
- **Validation:** SQL integrity queries
- **Automated testing:** Python `unittest`
- **Reporting use:** KPI view suitable for BI/reporting workflows

## Data Model

The schema defines three related tables:

| Table | Purpose |
|---|---|
| `departments` | Department name and region |
| `quarterly_budgets` | Department budget by fiscal quarter |
| `financial_transactions` | Transaction ledger reference and actual spend by department and quarter |

Primary and foreign keys define the relationships. Budget amounts must be greater than zero, and transaction actual amounts must be zero or greater. A department can have one budget record per fiscal quarter.

## Analytics & KPI Logic

The SQL script creates `vw_department_kpi_summary`. It first aggregates financial transactions by department and fiscal quarter, then joins the aggregated actual spend to each department's budget.

The view returns:

- Department name and region
- Fiscal quarter
- Budget amount and actual spend
- Dollar budget variance: actual spend minus budget
- Percentage variance relative to budget
- Risk indicator

**Risk classification implemented in the SQL view:**

| Condition | Classification |
|---|---|
| Actual spend exceeds budget by more than 10% | `HIGH_VARIANCE_RISK` |
| Actual spend exceeds budget but not by more than 10% | `WATCHLIST` |
| Actual spend is at or below budget | `ON_TARGET` |

## Data Integrity Checks

Run `sql/02_data_integrity_checks.sql` to inspect:

1. Transactions whose department reference does not match a department.
2. Duplicate ledger IDs.
3. Budget rows with a null or non-positive budget amount.

Each query is designed to return **zero rows when its check passes**.

## Repository Structure

```text
cloud-banking-financial-metrics-dashboard/
├── data/
│   └── seed.sql
├── sql/
│   ├── 01_schema.sql
│   ├── 02_data_integrity_checks.sql
│   └── 03_kpi_and_variance_views.sql
├── tests/
│   └── test_dashboard_sql.py
└── README.md
```

## Run the SQL Workflow

From the repository root, launch SQLite:

```bash
sqlite3
```

Then execute the scripts in order:

```sql
.read cloud-banking-financial-metrics-dashboard/sql/01_schema.sql
.read cloud-banking-financial-metrics-dashboard/data/seed.sql
.read cloud-banking-financial-metrics-dashboard/sql/02_data_integrity_checks.sql
.read cloud-banking-financial-metrics-dashboard/sql/03_kpi_and_variance_views.sql
SELECT * FROM vw_department_kpi_summary;
```

The included seed data is synthetic and uses two departments for fiscal quarter `2026-Q3`.

## Run the Automated Tests

From the repository root:

```bash
python -m unittest discover -s cloud-banking-financial-metrics-dashboard/tests -v
```

The project contains **5 SQL integration tests** covering:
- KPI view row count
- Aggregation of actuals before joining to budgets
- Budget variance percentage and risk classification
- Under-budget classification
- Data integrity queries returning no findings for the supplied seed data

## Continuous Integration

The repository's GitHub Actions workflow is configured to run the project test suites on Python **3.10, 3.11, and 3.12**.

[View GitHub Actions](https://github.com/jacoreanh03/security-login-activity-analyzer/actions)

## Scope & Assumptions

This is a portfolio analytics model using a small synthetic dataset. The risk labels are simple threshold-based indicators for demonstration, not formal credit, regulatory, or enterprise risk ratings. The repository contains SQL and tests; it does not include a published interactive Power BI or Tableau dashboard.

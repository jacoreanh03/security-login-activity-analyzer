# Cloud Banking & Financial Metrics Dashboard

Synthetic SQLite banking analytics model with integrity checks, budget variance calculations, and department KPI reporting for Power BI or Tableau.

## Workflow
1. Run `sql/01_schema.sql`.
2. Load `data/seed.sql`.
3. Run `sql/02_data_integrity_checks.sql`.
4. Create `vw_department_kpi_summary` with `sql/03_kpi_and_variance_views.sql`.

## Tests
```bash
python -m unittest discover -s cloud-banking-financial-metrics-dashboard/tests -v
```
Five integration tests validate the KPI view, pre-aggregated actuals, variance/risk logic, under-budget classification, and integrity queries. Synthetic data only.

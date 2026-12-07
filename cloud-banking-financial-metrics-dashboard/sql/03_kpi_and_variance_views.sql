DROP VIEW IF EXISTS vw_department_kpi_summary;
CREATE VIEW vw_department_kpi_summary AS
WITH actuals AS (SELECT department_id,fiscal_quarter,SUM(actual_amount) actual_spend FROM financial_transactions GROUP BY department_id,fiscal_quarter)
SELECT d.department_name,d.region,b.fiscal_quarter,b.budget_amount,COALESCE(a.actual_spend,0) actual_spend,
ROUND(COALESCE(a.actual_spend,0)-b.budget_amount,2) budget_variance,
ROUND(((COALESCE(a.actual_spend,0)-b.budget_amount)/b.budget_amount)*100,2) variance_pct,
CASE WHEN (COALESCE(a.actual_spend,0)-b.budget_amount)/b.budget_amount>0.10 THEN 'HIGH_VARIANCE_RISK'
WHEN COALESCE(a.actual_spend,0)>b.budget_amount THEN 'WATCHLIST' ELSE 'ON_TARGET' END risk_indicator
FROM quarterly_budgets b JOIN departments d ON d.department_id=b.department_id
LEFT JOIN actuals a ON a.department_id=b.department_id AND a.fiscal_quarter=b.fiscal_quarter;

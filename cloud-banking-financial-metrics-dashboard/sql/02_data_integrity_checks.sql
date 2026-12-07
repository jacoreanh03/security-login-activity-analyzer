-- Each query should return zero rows when its check passes.
SELECT t.transaction_id,t.department_id FROM financial_transactions t LEFT JOIN departments d ON d.department_id=t.department_id WHERE d.department_id IS NULL;
SELECT ledger_id,COUNT(*) AS occurrence_count FROM financial_transactions GROUP BY ledger_id HAVING COUNT(*)>1;
SELECT budget_id,department_id,fiscal_quarter,budget_amount FROM quarterly_budgets WHERE budget_amount IS NULL OR budget_amount<=0;

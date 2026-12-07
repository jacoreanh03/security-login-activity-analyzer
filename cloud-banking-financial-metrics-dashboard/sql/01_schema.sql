PRAGMA foreign_keys=ON;
CREATE TABLE departments(department_id INTEGER PRIMARY KEY,department_name TEXT NOT NULL,region TEXT NOT NULL);
CREATE TABLE quarterly_budgets(budget_id INTEGER PRIMARY KEY,department_id INTEGER NOT NULL REFERENCES departments(department_id),fiscal_quarter TEXT NOT NULL,budget_amount REAL NOT NULL CHECK(budget_amount>0),UNIQUE(department_id,fiscal_quarter));
CREATE TABLE financial_transactions(transaction_id INTEGER PRIMARY KEY,ledger_id TEXT NOT NULL,department_id INTEGER NOT NULL REFERENCES departments(department_id),fiscal_quarter TEXT NOT NULL,actual_amount REAL NOT NULL CHECK(actual_amount>=0));

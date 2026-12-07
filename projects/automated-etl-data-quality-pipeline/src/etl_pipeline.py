"""CSV-to-SQLite ETL pipeline with validation and quarantine reporting."""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass
class ETLResult:
    rows_read: int
    rows_loaded: int
    rows_quarantined: int
    elapsed_seconds: float
    issues_by_type: dict[str, int]


def read_csv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open("r", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def create_schema(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            customer_name TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount >= 0),
            currency TEXT NOT NULL,
            transaction_timestamp TEXT NOT NULL,
            FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
        );
        CREATE TABLE IF NOT EXISTS data_quality_issues (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_row INTEGER NOT NULL,
            transaction_id TEXT,
            issue_type TEXT NOT NULL,
            details TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_transactions_customer
            ON transactions(customer_id);
        CREATE INDEX IF NOT EXISTS idx_transactions_timestamp
            ON transactions(transaction_timestamp);
    """)


def load_customers(connection: sqlite3.Connection, rows: Iterable[dict[str, str]]) -> int:
    clean = []
    seen = set()
    for row in rows:
        customer_id = (row.get("customer_id") or "").strip()
        name = (row.get("customer_name") or "").strip()
        if customer_id and name and customer_id not in seen:
            clean.append((customer_id, name))
            seen.add(customer_id)
    connection.executemany(
        "INSERT OR REPLACE INTO customers(customer_id, customer_name) VALUES (?, ?)", clean
    )
    return len(clean)


def run_pipeline(
    customers_csv: str | Path,
    transactions_csv: str | Path,
    database_path: str | Path,
    quarantine_csv: str | Path | None = None,
) -> ETLResult:
    started = time.perf_counter()
    customers = read_csv(customers_csv)
    transactions = read_csv(transactions_csv)
    connection = sqlite3.connect(str(database_path))
    issues: list[dict[str, object]] = []
    accepted: list[tuple[str, str, float, str, str]] = []
    issue_counts: dict[str, int] = {}
    try:
        create_schema(connection)
        load_customers(connection, customers)
        known_customers = {
            row[0] for row in connection.execute("SELECT customer_id FROM customers")
        }
        seen_transactions: set[str] = set()
        for row_number, row in enumerate(transactions, start=2):
            transaction_id = (row.get("transaction_id") or "").strip()
            customer_id = (row.get("customer_id") or "").strip()
            amount_text = (row.get("amount") or "").strip()
            currency = (row.get("currency") or "").strip().upper()
            timestamp = (row.get("transaction_timestamp") or "").strip()
            row_issues: list[tuple[str, str]] = []
            if not transaction_id:
                row_issues.append(("missing_transaction_id", "transaction_id is required"))
            elif transaction_id in seen_transactions:
                row_issues.append(("duplicate_transaction_id", "transaction_id appears more than once"))
            else:
                seen_transactions.add(transaction_id)
            if not customer_id:
                row_issues.append(("missing_customer_id", "customer_id is required"))
            elif customer_id not in known_customers:
                row_issues.append(("unknown_customer", f"customer_id {customer_id!r} is not in customers"))
            try:
                amount = float(amount_text)
                if amount < 0:
                    row_issues.append(("negative_amount", "amount must be zero or greater"))
            except (TypeError, ValueError):
                amount = 0.0
                row_issues.append(("invalid_amount", f"amount {amount_text!r} is not numeric"))
            if not currency:
                row_issues.append(("missing_currency", "currency is required"))
            if not timestamp:
                row_issues.append(("missing_timestamp", "transaction_timestamp is required"))
            if row_issues:
                for issue_type, details in row_issues:
                    issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1
                    issues.append({
                        "source_row": row_number,
                        "transaction_id": transaction_id,
                        "issue_type": issue_type,
                        "details": details,
                    })
            else:
                accepted.append((transaction_id, customer_id, amount, currency, timestamp))

        connection.executemany("""
            INSERT OR IGNORE INTO transactions
            (transaction_id, customer_id, amount, currency, transaction_timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, accepted)
        connection.executemany("""
            INSERT INTO data_quality_issues(source_row, transaction_id, issue_type, details)
            VALUES (:source_row, :transaction_id, :issue_type, :details)
        """, issues)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    if quarantine_csv is not None:
        target = Path(quarantine_csv)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", newline="", encoding="utf-8") as handle:
            fields = ["source_row", "transaction_id", "issue_type", "details"]
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(issues)

    return ETLResult(
        rows_read=len(transactions),
        rows_loaded=len(accepted),
        rows_quarantined=len({issue["source_row"] for issue in issues}),
        elapsed_seconds=time.perf_counter() - started,
        issues_by_type=issue_counts,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate transaction CSV data and load clean rows into SQLite.")
    parser.add_argument("--customers", default="data/customers.csv")
    parser.add_argument("--transactions", default="data/transactions.csv")
    parser.add_argument("--database", default="output/analytics.db")
    parser.add_argument("--quarantine", default="output/quarantine.csv")
    args = parser.parse_args()
    result = run_pipeline(args.customers, args.transactions, args.database, args.quarantine)
    print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    main()

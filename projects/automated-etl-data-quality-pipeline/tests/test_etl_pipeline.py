import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.etl_pipeline import run_pipeline


class ETLPipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)
        self.customers = self.folder / "customers.csv"
        self.transactions = self.folder / "transactions.csv"
        self.database = self.folder / "output.db"
        self.quarantine = self.folder / "quarantine.csv"
        with self.customers.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["customer_id", "customer_name"])
            writer.writerows([["C001", "Avery"], ["C002", "Jordan"]])

    def tearDown(self):
        self.temp.cleanup()

    def write_transactions(self, rows):
        with self.transactions.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["transaction_id", "customer_id", "amount", "currency", "transaction_timestamp"])
            writer.writerows(rows)

    def test_loads_valid_rows_into_sqlite(self):
        self.write_transactions([["T001", "C001", "12.50", "usd", "2026-01-01"]])
        result = run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        self.assertEqual((result.rows_read, result.rows_loaded, result.rows_quarantined), (1, 1, 0))
        with sqlite3.connect(self.database) as db:
            row = db.execute("SELECT amount, currency FROM transactions").fetchone()
        self.assertEqual(row, (12.5, "USD"))

    def test_quarantines_duplicate_transaction_id(self):
        self.write_transactions([
            ["T001", "C001", "12.50", "USD", "2026-01-01"],
            ["T001", "C002", "13.00", "USD", "2026-01-02"],
        ])
        result = run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        self.assertEqual(result.rows_loaded, 1)
        self.assertEqual(result.rows_quarantined, 1)
        self.assertEqual(result.issues_by_type["duplicate_transaction_id"], 1)

    def test_quarantines_unknown_customer(self):
        self.write_transactions([["T001", "C999", "12.50", "USD", "2026-01-01"]])
        result = run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        self.assertEqual(result.rows_loaded, 0)
        self.assertEqual(result.issues_by_type["unknown_customer"], 1)

    def test_quarantines_non_numeric_amount(self):
        self.write_transactions([["T001", "C001", "twelve", "USD", "2026-01-01"]])
        result = run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        self.assertEqual(result.rows_quarantined, 1)
        self.assertEqual(result.issues_by_type["invalid_amount"], 1)

    def test_quarantines_negative_amount(self):
        self.write_transactions([["T001", "C001", "-1", "USD", "2026-01-01"]])
        result = run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        self.assertEqual(result.issues_by_type["negative_amount"], 1)

    def test_quarantines_missing_required_fields(self):
        self.write_transactions([["", "C001", "2.00", "", ""]])
        result = run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        self.assertEqual(result.rows_loaded, 0)
        self.assertIn("missing_transaction_id", result.issues_by_type)
        self.assertIn("missing_currency", result.issues_by_type)
        self.assertIn("missing_timestamp", result.issues_by_type)

    def test_writes_issue_details_to_quarantine_csv(self):
        self.write_transactions([["T001", "C001", "bad", "USD", "2026-01-01"]])
        run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        with self.quarantine.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(rows[0]["issue_type"], "invalid_amount")

    def test_empty_input_is_supported(self):
        self.write_transactions([])
        result = run_pipeline(self.customers, self.transactions, self.database, self.quarantine)
        self.assertEqual((result.rows_read, result.rows_loaded), (0, 0))


if __name__ == "__main__":
    unittest.main()

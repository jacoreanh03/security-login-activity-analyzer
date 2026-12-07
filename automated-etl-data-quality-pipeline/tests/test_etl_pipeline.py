import json
import tempfile
import unittest
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))
from etl_pipeline import ETLPipeline

class ETLPipelineUnitTests(unittest.TestCase):
    def setUp(self):
        self.pipeline = ETLPipeline()
        self.pipeline.seed()

    def tearDown(self):
        self.pipeline.close()

    def row(self, **overrides):
        record = {"transaction_id":"T001","account_id":"A001","amount":"10.50","currency":"usd"}
        record.update(overrides)
        return record

    def test_valid_record_loads(self): self.assertEqual(self.pipeline.process_rows([self.row()])["loaded"], 1)
    def test_valid_record_currency_normalized(self):
        self.pipeline.process_rows([self.row(currency="eur")])
        self.assertEqual(self.pipeline.conn.execute("SELECT currency FROM transactions").fetchone()[0], "EUR")
    def test_whitespace_is_trimmed_from_fields(self):
        self.pipeline.process_rows([self.row(transaction_id=" T002 ", account_id=" A001 ", amount=" 2.5 ", currency=" usd ")])
        self.assertEqual(self.pipeline.conn.execute("SELECT transaction_id, account_id, amount, currency FROM transactions").fetchone(), ("T002","A001",2.5,"USD"))
    def test_small_positive_boundary_amount_is_accepted(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="0.000001")])["loaded"], 1)
    def test_large_finite_amount_is_accepted(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="999999999999.99")])["loaded"], 1)
    def test_missing_transaction_id_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(transaction_id="")])["quarantined"], 1)
    def test_missing_account_id_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(account_id="")])["quarantined"], 1)
    def test_missing_amount_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="")])["quarantined"], 1)
    def test_missing_currency_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(currency="")])["quarantined"], 1)
    def test_none_required_value_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(amount=None)])["quarantined"], 1)
    def test_zero_amount_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="0")])["quarantined"], 1)
    def test_negative_amount_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="-1")])["quarantined"], 1)
    def test_non_numeric_amount_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="ten")])["quarantined"], 1)
    def test_infinite_amount_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="inf")])["quarantined"], 1)
    def test_nan_amount_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(amount="nan")])["quarantined"], 1)
    def test_unknown_account_foreign_key_is_quarantined(self): self.assertEqual(self.pipeline.process_rows([self.row(account_id="UNKNOWN")])["quarantined"], 1)
    def test_duplicate_id_within_same_batch_is_quarantined(self):
        result=self.pipeline.process_rows([self.row(),self.row()])
        self.assertEqual((result["loaded"],result["quarantined"]),(1,1))
    def test_duplicate_id_across_batches_is_quarantined(self):
        self.pipeline.process_rows([self.row()])
        self.assertEqual(self.pipeline.process_rows([self.row()])["quarantined"],1)
    def test_distinct_ids_in_batch_both_load(self):
        self.assertEqual(self.pipeline.process_rows([self.row(),self.row(transaction_id="T002")])["loaded"],2)
    def test_audit_reason_records_validation_failure(self):
        self.pipeline.process_rows([self.row(amount="0")])
        self.assertEqual(self.pipeline.conn.execute("SELECT error_reason FROM audit_errors").fetchone()[0],"NON_POSITIVE_AMOUNT")
    def test_audit_payload_preserves_original_values(self):
        original=self.row(transaction_id=" T009 ",amount="bad")
        self.pipeline.process_rows([original])
        payload=self.pipeline.conn.execute("SELECT raw_payload FROM audit_errors").fetchone()[0]
        self.assertEqual(json.loads(payload),original)
    def test_audit_row_has_timestamp(self):
        self.pipeline.process_rows([self.row(amount="bad")])
        self.assertTrue(self.pipeline.conn.execute("SELECT logged_at FROM audit_errors").fetchone()[0].endswith("+00:00"))
    def test_csv_ingestion_loads_valid_record(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"input.csv"
            path.write_text("transaction_id,account_id,amount,currency\nCSV1,A001,12.5,usd\n",encoding="utf-8")
            self.assertEqual(self.pipeline.process_csv(path)["loaded"],1)
    def test_csv_ingestion_quarantines_invalid_record(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"input.csv"
            path.write_text("transaction_id,account_id,amount,currency\nCSV2,A001,-3,usd\n",encoding="utf-8")
            self.assertEqual(self.pipeline.process_csv(path)["quarantined"],1)
    def test_batch_returns_nonnegative_elapsed_time(self):
        result=self.pipeline.process_rows([self.row(transaction_id=f"B{i}") for i in range(20)])
        self.assertGreaterEqual(result["elapsed_ms"],0)
        self.assertEqual(result["loaded"],20)
    def test_larger_batch_processes_expected_record_count(self):
        rows=[self.row(transaction_id=f"LOAD{i}",amount=str(i+1)) for i in range(500)]
        result=self.pipeline.process_rows(rows)
        self.assertEqual(result["loaded"],500)
        self.assertEqual(self.pipeline.conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0],500)
    def test_foreign_key_enforcement_enabled(self): self.assertEqual(self.pipeline.conn.execute("PRAGMA foreign_keys").fetchone()[0],1)
    def test_account_date_index_exists(self):
        indexes={row[1] for row in self.pipeline.conn.execute("PRAGMA index_list(transactions)")}
        self.assertIn("idx_tx_account_date",indexes)

if __name__ == "__main__": unittest.main()

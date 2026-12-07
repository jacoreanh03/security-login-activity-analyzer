import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from etl_pipeline import ETLPipeline
class Tests(unittest.TestCase):
 def setUp(self):
  self.p=ETLPipeline(); self.p.seed()
 def tearDown(self): self.p.close()
 def row(self,**kw):
  r={"transaction_id":"T1","account_id":"A001","amount":"10.5","currency":"usd"}; r.update(kw); return r
 def test_valid_load(self): self.assertEqual(self.p.process_rows([self.row()])["loaded"],1)
 def test_missing_id(self): self.assertEqual(self.p.process_rows([self.row(transaction_id="")])["quarantined"],1)
 def test_missing_account(self): self.assertEqual(self.p.process_rows([self.row(account_id="")])["quarantined"],1)
 def test_missing_amount(self): self.assertEqual(self.p.process_rows([self.row(amount="")])["quarantined"],1)
 def test_missing_currency(self): self.assertEqual(self.p.process_rows([self.row(currency="")])["quarantined"],1)
 def test_bad_numeric(self): self.assertEqual(self.p.process_rows([self.row(amount="abc")])["quarantined"],1)
 def test_zero(self): self.assertEqual(self.p.process_rows([self.row(amount="0")])["quarantined"],1)
 def test_negative(self): self.assertEqual(self.p.process_rows([self.row(amount="-1")])["quarantined"],1)
 def test_unknown_account(self): self.assertEqual(self.p.process_rows([self.row(account_id="X")])["quarantined"],1)
 def test_duplicate(self): self.assertEqual(self.p.process_rows([self.row(),self.row()])["quarantined"],1)
 def test_audit_reason(self):
  self.p.process_rows([self.row(amount="0")]); self.assertEqual(self.p.conn.execute("SELECT error_reason FROM audit_errors").fetchone()[0],"NON_POSITIVE_AMOUNT")
 def test_foreign_keys(self): self.assertEqual(self.p.conn.execute("PRAGMA foreign_keys").fetchone()[0],1)
if __name__=="__main__": unittest.main()

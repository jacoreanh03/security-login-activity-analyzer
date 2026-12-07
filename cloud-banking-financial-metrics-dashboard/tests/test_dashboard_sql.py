import sqlite3,unittest
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
 def setUp(self):
  self.db=sqlite3.connect(":memory:"); self.db.execute("PRAGMA foreign_keys=ON")
  self.db.executescript((BASE/"sql/01_schema.sql").read_text()); self.db.executescript((BASE/"data/seed.sql").read_text()); self.db.executescript((BASE/"sql/03_kpi_and_variance_views.sql").read_text())
 def tearDown(self): self.db.close()
 def test_two_department_rows(self): self.assertEqual(self.db.execute("SELECT COUNT(*) FROM vw_department_kpi_summary").fetchone()[0],2)
 def test_actuals_aggregate_before_join(self): self.assertEqual(self.db.execute("SELECT actual_spend FROM vw_department_kpi_summary WHERE department_name='Retail Banking'").fetchone()[0],120000)
 def test_variance_and_risk(self): self.assertEqual(self.db.execute("SELECT variance_pct,risk_indicator FROM vw_department_kpi_summary WHERE department_name='Retail Banking'").fetchone(),(20.0,"HIGH_VARIANCE_RISK"))
 def test_under_budget(self): self.assertEqual(self.db.execute("SELECT risk_indicator FROM vw_department_kpi_summary WHERE department_name='Commercial Lending'").fetchone()[0],"ON_TARGET")
 def test_integrity_queries(self):
  sql=(BASE/"sql/02_data_integrity_checks.sql").read_text()
  for q in [x.strip() for x in sql.split(";") if x.strip()]:
   if q.startswith("--"): q=q.split("\n",1)[1]
   self.assertEqual(self.db.execute(q).fetchall(),[])
if __name__=="__main__": unittest.main()

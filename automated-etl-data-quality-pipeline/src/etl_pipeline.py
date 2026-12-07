import csv, json, sqlite3, time
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS customers(customer_id TEXT PRIMARY KEY, full_name TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('ACTIVE','SUSPENDED')));
CREATE TABLE IF NOT EXISTS accounts(account_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id), account_type TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS transactions(transaction_id TEXT PRIMARY KEY, account_id TEXT NOT NULL REFERENCES accounts(account_id), amount REAL NOT NULL CHECK(amount>0), currency TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit_errors(error_id INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id TEXT, raw_payload TEXT NOT NULL, error_reason TEXT NOT NULL, logged_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_tx_account_date ON transactions(account_id,created_at);
"""
class ETLPipeline:
    def __init__(self, db_path=":memory:"):
        self.conn=sqlite3.connect(str(db_path)); self.conn.execute("PRAGMA foreign_keys=ON"); self.conn.executescript(SCHEMA)
    def seed(self):
        self.conn.execute("INSERT OR IGNORE INTO customers VALUES('C001','Sample Customer','ACTIVE')")
        self.conn.execute("INSERT OR IGNORE INTO accounts VALUES('A001','C001','CHECKING')"); self.conn.commit()
    def validate(self,row):
        keys=("transaction_id","account_id","amount","currency"); v={k:str(row.get(k) or "").strip() for k in keys}
        if any(not v[k] for k in keys): return False,"MISSING_REQUIRED_FIELD"
        try: amount=float(v["amount"])
        except ValueError: return False,"INVALID_NUMERIC_AMOUNT"
        if amount<=0: return False,"NON_POSITIVE_AMOUNT"
        if not amount<float("inf"): return False,"INVALID_NUMERIC_AMOUNT"
        if self.conn.execute("SELECT 1 FROM transactions WHERE transaction_id=?",(v["transaction_id"],)).fetchone(): return False,"DUPLICATE_TRANSACTION_ID"
        if not self.conn.execute("SELECT 1 FROM accounts WHERE account_id=?",(v["account_id"],)).fetchone(): return False,"UNKNOWN_ACCOUNT"
        return True,"VALID"
    def process_rows(self,rows):
        start=time.perf_counter(); loaded=quarantined=0
        for row in rows:
            ok,reason=self.validate(row); now=datetime.now(timezone.utc).isoformat()
            if ok:
                self.conn.execute("INSERT INTO transactions VALUES(?,?,?,?,?)",(row["transaction_id"].strip(),row["account_id"].strip(),float(row["amount"]),row["currency"].strip().upper(),row.get("created_at") or now)); loaded+=1
            else:
                self.conn.execute("INSERT INTO audit_errors(transaction_id,raw_payload,error_reason,logged_at) VALUES(?,?,?,?)",(row.get("transaction_id"),json.dumps(row,sort_keys=True),reason,now)); quarantined+=1
        self.conn.commit()
        return {"loaded":loaded,"quarantined":quarantined,"elapsed_ms":round((time.perf_counter()-start)*1000,3)}
    def process_csv(self,path):
        with open(path,newline="",encoding="utf-8") as f: return self.process_rows(list(csv.DictReader(f)))
    def close(self): self.conn.close()
def main():
    root=Path(__file__).resolve().parents[1]; p=ETLPipeline(root/"data"/"pipeline.db"); p.seed(); print(p.process_csv(root/"data"/"transactions.csv")); p.close()
if __name__=="__main__": main()

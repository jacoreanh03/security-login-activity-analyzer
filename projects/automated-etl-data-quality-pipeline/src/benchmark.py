"""Generate deterministic synthetic records and benchmark the ETL pipeline."""
import argparse
import csv
import tempfile
from pathlib import Path

from etl_pipeline import run_pipeline


def generate_data(folder: Path, record_count: int) -> tuple[Path, Path]:
    customers_path = folder / "customers.csv"
    transactions_path = folder / "transactions.csv"
    with customers_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["customer_id", "customer_name"])
        for index in range(1, record_count + 1):
            writer.writerow([f"C{index:06d}", f"Customer {index}"])
    with transactions_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["transaction_id", "customer_id", "amount", "currency", "transaction_timestamp"])
        for index in range(1, record_count + 1):
            writer.writerow([f"T{index:07d}", f"C{index:06d}", f"{(index % 5000) / 100:.2f}", "USD", "2026-01-01T12:00:00"])
    return customers_path, transactions_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--records", type=int, default=50000)
    args = parser.parse_args()
    if args.records < 1:
        parser.error("--records must be at least 1")
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        customers, transactions = generate_data(folder, args.records)
        result = run_pipeline(customers, transactions, folder / "benchmark.db")
        print(f"Rows read: {result.rows_read}")
        print(f"Rows loaded: {result.rows_loaded}")
        print(f"Rows quarantined: {result.rows_quarantined}")
        print(f"Elapsed seconds: {result.elapsed_seconds:.4f}")


if __name__ == "__main__":
    main()

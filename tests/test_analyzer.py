import csv
import tempfile
import unittest
from pathlib import Path

from src.analyzer import analyze_file, analyze_lines, parse_log_line, write_csv_report


class TestLogParsing(unittest.TestCase):
    def test_parses_valid_success_record(self):
        self.assertEqual(parse_log_line("2026-10-01T08:01:00Z 192.168.1.10 SUCCESS"), ("192.168.1.10", "SUCCESS"))

    def test_parses_valid_failed_record(self):
        self.assertEqual(parse_log_line("2026-10-01T08:01:00Z 10.0.0.8 FAIL"), ("10.0.0.8", "FAIL"))

    def test_rejects_malformed_record(self):
        self.assertIsNone(parse_log_line("malformed record"))

    def test_rejects_invalid_ipv4_address(self):
        self.assertIsNone(parse_log_line("2026-10-01T08:01:00Z 999.1.1.1 FAIL"))

    def test_rejects_ipv6_address(self):
        self.assertIsNone(parse_log_line("2026-10-01T08:01:00Z 2001:db8::1 FAIL"))


class TestAnalysis(unittest.TestCase):
    def test_counts_success_and_failed_events(self):
        result = analyze_lines(["2026-10-01T08:01:00Z 10.0.0.1 SUCCESS", "2026-10-01T08:02:00Z 10.0.0.1 FAIL"])
        self.assertEqual(result["counts_by_ip"]["10.0.0.1"], {"success": 1, "failed": 1})
        self.assertEqual(result["total_valid_events"], 2)

    def test_flags_ip_at_exact_threshold(self):
        lines = [f"2026-10-01T08:0{i}:00Z 10.0.0.2 FAIL" for i in range(1, 6)]
        self.assertEqual(analyze_lines(lines, threshold=5)["flagged_ips"], [{"ip_address": "10.0.0.2", "failed_attempts": 5}])

    def test_does_not_flag_below_threshold(self):
        self.assertEqual(analyze_lines(["2026-10-01T08:01:00Z 10.0.0.2 FAIL"] * 4, threshold=5)["flagged_ips"], [])

    def test_counts_and_skips_malformed_records(self):
        result = analyze_lines(["bad record", "2026-10-01T08:01:00Z 10.0.0.1 FAIL", "2026-10-01T08:02:00Z 300.1.1.1 FAIL"])
        self.assertEqual(result["malformed_entries"], 2)
        self.assertEqual(result["total_valid_events"], 1)

    def test_rejects_invalid_thresholds(self):
        for threshold in (0, -1, 1.5, True):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                analyze_lines([], threshold=threshold)

    def test_sorts_flagged_ips_by_count_then_address(self):
        lines = ["2026-10-01T08:01:00Z 10.0.0.9 FAIL", "2026-10-01T08:02:00Z 10.0.0.2 FAIL", "2026-10-01T08:03:00Z 10.0.0.2 FAIL"]
        self.assertEqual([row["ip_address"] for row in analyze_lines(lines, threshold=1)["flagged_ips"]], ["10.0.0.2", "10.0.0.9"])


class TestFileAndReportWorkflow(unittest.TestCase):
    def test_csv_export_creates_parent_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "nested" / "flagged.csv"
            write_csv_report([{"ip_address": "10.0.0.3", "failed_attempts": 6}], output)
            with output.open(newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))
        self.assertEqual(rows[0], {"ip_address": "10.0.0.3", "failed_attempts": "6"})

    def test_end_to_end_file_analysis(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_file, output_file = root / "events.log", root / "reports" / "findings.csv"
            input_file.write_text("2026-10-01T08:01:00Z 10.0.0.5 FAIL\n" * 3, encoding="utf-8")
            result = analyze_file(input_file, output_file, threshold=3)
            self.assertEqual(len(result["flagged_ips"]), 1)
            self.assertTrue(output_file.exists())


if __name__ == "__main__":
    unittest.main()

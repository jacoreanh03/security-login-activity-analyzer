import csv
import tempfile
import unittest
from pathlib import Path
from src.analyzer import analyze_file, analyze_lines, parse_log_line, write_csv_report

SIMPLE_FAIL="2026-10-01T08:01:00Z 10.0.0.8 FAIL"
SIMPLE_SUCCESS="2026-10-01T08:01:00Z 10.0.0.8 SUCCESS"
SSH_FAIL="Dec 01 10:00:00 host sshd[123]: Failed password for alice from 192.0.2.10 port 22 ssh2"
SSH_INVALID_USER="Dec 01 10:01:00 host sshd[124]: Failed password for invalid user guest from 192.0.2.11 port 22 ssh2"
SSH_ACCEPTED="Dec 01 10:02:00 host sshd[125]: Accepted password for bob from 192.0.2.12 port 22 ssh2"

class TestLogParsing(unittest.TestCase):
    def test_parses_valid_success_record(self): self.assertEqual(parse_log_line(SIMPLE_SUCCESS),("10.0.0.8","SUCCESS"))
    def test_parses_valid_failed_record(self): self.assertEqual(parse_log_line(SIMPLE_FAIL),("10.0.0.8","FAIL"))
    def test_parses_standard_failed_ssh_login(self): self.assertEqual(parse_log_line(SSH_FAIL),("192.0.2.10","FAIL"))
    def test_parses_standard_accepted_ssh_login(self): self.assertEqual(parse_log_line(SSH_ACCEPTED),("192.0.2.12","SUCCESS"))
    def test_parses_ssh_invalid_user_format(self): self.assertEqual(parse_log_line(SSH_INVALID_USER),("192.0.2.11","FAIL"))
    def test_extracts_ip_from_ssh_record(self): self.assertEqual(parse_log_line(SSH_FAIL)[0],"192.0.2.10")
    def test_rejects_malformed_record(self): self.assertIsNone(parse_log_line("malformed record"))
    def test_rejects_invalid_ipv4_address(self): self.assertIsNone(parse_log_line("2026-10-01T08:01:00Z 999.1.1.1 FAIL"))
    def test_rejects_ipv6_address(self): self.assertIsNone(parse_log_line("2026-10-01T08:01:00Z 2001:db8::1 FAIL"))
    def test_blank_line_is_not_a_login_event(self): self.assertIsNone(parse_log_line("   "))
    def test_rejects_truncated_ssh_line(self): self.assertIsNone(parse_log_line("Dec 01 10:00:00 host sshd[123]: Failed password for alice"))
    def test_rejects_corrupted_ssh_ip(self): self.assertIsNone(parse_log_line(SSH_FAIL.replace("192.0.2.10","not-an-ip")))

class TestAnalysis(unittest.TestCase):
    def test_counts_success_and_failed_events(self):
        result=analyze_lines([SIMPLE_SUCCESS,SIMPLE_FAIL])
        self.assertEqual(result["counts_by_ip"]["10.0.0.8"],{"success":1,"failed":1})
        self.assertEqual(result["total_valid_events"],2)
    def test_flags_below_threshold(self): self.assertEqual(analyze_lines([SIMPLE_FAIL]*4,threshold=5)["flagged_ips"],[])
    def test_flags_at_threshold(self): self.assertEqual(analyze_lines([SIMPLE_FAIL]*5,threshold=5)["flagged_ips"][0]["failed_attempts"],5)
    def test_flags_above_threshold(self): self.assertEqual(analyze_lines([SIMPLE_FAIL]*6,threshold=5)["flagged_ips"][0]["failed_attempts"],6)
    def test_custom_threshold_override(self): self.assertEqual(len(analyze_lines([SIMPLE_FAIL]*2,threshold=2)["flagged_ips"]),1)
    def test_rejects_invalid_threshold_with_value_error(self):
        for value in (0,-1,1.5,True):
            with self.subTest(value=value),self.assertRaises(ValueError): analyze_lines([],threshold=value)
    def test_success_and_failure_counts_are_separate_per_ip(self):
        result=analyze_lines([SIMPLE_SUCCESS,SIMPLE_SUCCESS,SIMPLE_FAIL])
        self.assertEqual(result["counts_by_ip"]["10.0.0.8"],{"success":2,"failed":1})
    def test_counts_blank_and_corrupt_lines_as_malformed(self):
        result=analyze_lines(["","   ","truncated",SIMPLE_FAIL])
        self.assertEqual(result["malformed_entries"],3)
    def test_sorts_by_failure_count_then_ip(self):
        lines=["2026-10-01T08:01:00Z 10.0.0.9 FAIL","2026-10-01T08:02:00Z 10.0.0.2 FAIL","2026-10-01T08:03:00Z 10.0.0.2 FAIL"]
        self.assertEqual([r["ip_address"] for r in analyze_lines(lines,threshold=1)["flagged_ips"]],["10.0.0.2","10.0.0.9"])
    def test_ssh_events_aggregate_by_source_ip(self):
        result=analyze_lines([SSH_FAIL]*2+[SSH_ACCEPTED],threshold=2)
        self.assertEqual(result["flagged_ips"][0],{"ip_address":"192.0.2.10","failed_attempts":2})

class TestFileAndReportWorkflow(unittest.TestCase):
    def test_csv_export_creates_parent_directory_and_rows(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"nested"/"flagged.csv"
            write_csv_report([{"ip_address":"10.0.0.3","failed_attempts":6}],out)
            with out.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
        self.assertEqual(rows[0],{"ip_address":"10.0.0.3","failed_attempts":"6"})
    def test_single_file_scan(self):
        with tempfile.TemporaryDirectory() as d:
            source,out=Path(d)/"one.log",Path(d)/"out.csv"
            source.write_text(SIMPLE_FAIL+"\n",encoding="utf-8")
            result=analyze_file(source,out,threshold=1)
        self.assertEqual(result["files_scanned"],1)
        self.assertEqual(result["total_failed"],1)
    def test_recursive_directory_scan(self):
        with tempfile.TemporaryDirectory() as d:
            nested=Path(d)/"a"/"b"; nested.mkdir(parents=True)
            (nested/"events.log").write_text(SSH_FAIL+"\n",encoding="utf-8")
            result=analyze_file(d,Path(d)/"report.csv",threshold=1)
        self.assertEqual(result["files_scanned"],1)
        self.assertEqual(result["total_failed"],1)
    def test_empty_directory_returns_zero_events_and_writes_header(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"empty.csv"
            result=analyze_file(d,out)
            self.assertEqual(result["files_scanned"],0)
            self.assertEqual(result["total_valid_events"],0)
            self.assertEqual(out.read_text(encoding="utf-8").strip(),"ip_address,failed_attempts")
    def test_end_to_end_ssh_file_analysis_and_csv(self):
        with tempfile.TemporaryDirectory() as d:
            source,out=Path(d)/"auth.log",Path(d)/"reports"/"findings.csv"
            source.write_text((SSH_FAIL+"\n")*3,encoding="utf-8")
            result=analyze_file(source,out,threshold=3)
            with out.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
        self.assertEqual(result["flagged_ips"][0]["failed_attempts"],3)
        self.assertEqual(rows[0]["ip_address"],"192.0.2.10")

if __name__ == "__main__": unittest.main()

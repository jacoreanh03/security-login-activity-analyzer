"""Command-line entry point for the Security Login Activity Analyzer."""
import argparse
import sys
from pathlib import Path

from analyzer import analyze_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze synthetic authentication logs for repeated failed logins.")
    parser.add_argument("--input", default="data/sample_auth.log", help="Input log path")
    parser.add_argument("--output", default="reports/flagged_ips.csv", help="CSV report path")
    parser.add_argument("--threshold", type=int, default=5, help="Failed-login threshold")
    args = parser.parse_args()
    try:
        result = analyze_file(args.input, args.output, args.threshold)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print("Security Login Activity Analyzer")
    print("--------------------------------")
    print(f"Valid events analyzed: {result['total_valid_events']}")
    print(f"Successful logins: {result['total_success']}")
    print(f"Failed logins: {result['total_failed']}")
    print(f"Malformed entries skipped: {result['malformed_entries']}")
    print(f"Failure threshold: {result['threshold']}")
    print(f"Flagged IP addresses: {len(result['flagged_ips'])}")
    print(f"CSV report saved to: {Path(args.output)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

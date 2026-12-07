"""Analyze synthetic and SSH-style authentication logs."""
from __future__ import annotations
import csv
import ipaddress
import re
from collections import defaultdict
from pathlib import Path
from typing import Iterable

SIMPLE_PATTERN = re.compile(r"^(?P<timestamp>\\S+)\\s+(?P<ip>\\S+)\\s+(?P<status>SUCCESS|FAIL)$")
SSH_PATTERN = re.compile(
    r"^(?P<timestamp>\\S+\\s+\\d+\\s+\\d{2}:\\d{2}:\\d{2})\\s+\\S+\\s+sshd\\[\\d+\\]:\\s+"
    r"(?P<verb>Failed|Accepted)\\s+password\\s+for\\s+(?:(?P<invalid>invalid\\s+user)\\s+)?"
    r"(?P<user>\\S+)\\s+from\\s+(?P<ip>\\S+)(?:\\s+.*)?$"
)

def parse_log_line(line: str) -> tuple[str, str] | None:
    """Return (IPv4 address, SUCCESS/FAIL) for supported records; else None."""
    line = line.strip()
    match = SIMPLE_PATTERN.fullmatch(line)
    if match:
        raw_ip, status = match.group("ip"), match.group("status")
    else:
        match = SSH_PATTERN.fullmatch(line)
        if match is None:
            return None
        raw_ip = match.group("ip")
        status = "FAIL" if match.group("verb") == "Failed" else "SUCCESS"
    try:
        address = ipaddress.ip_address(raw_ip)
    except ValueError:
        return None
    if address.version != 4:
        return None
    return str(address), status

def analyze_lines(lines: Iterable[str], threshold: int = 5) -> dict:
    if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 1:
        raise ValueError("threshold must be a positive integer")
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"success": 0, "failed": 0})
    malformed = 0
    for line in lines:
        parsed = parse_log_line(line)
        if parsed is None:
            malformed += 1
            continue
        ip, status = parsed
        counts[ip]["success" if status == "SUCCESS" else "failed"] += 1
    flagged = [
        {"ip_address": ip, "failed_attempts": values["failed"]}
        for ip, values in counts.items() if values["failed"] >= threshold
    ]
    flagged.sort(key=lambda row: (-row["failed_attempts"], row["ip_address"]))
    total_success = sum(values["success"] for values in counts.values())
    total_failed = sum(values["failed"] for values in counts.values())
    return {
        "counts_by_ip": dict(counts), "flagged_ips": flagged,
        "malformed_entries": malformed, "threshold": threshold,
        "total_success": total_success, "total_failed": total_failed,
        "total_valid_events": total_success + total_failed,
    }

def write_csv_report(flagged_ips: list[dict], output_path: str | Path) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["ip_address", "failed_attempts"])
        writer.writeheader()
        writer.writerows(flagged_ips)

def analyze_file(input_path: str | Path, output_path: str | Path, threshold: int = 5) -> dict:
    """Analyze one log file or recursively scan .log files in a directory."""
    source = Path(input_path)
    if source.is_file():
        files = [source]
    elif source.is_dir():
        files = sorted(source.rglob("*.log"))
    else:
        raise FileNotFoundError(source)
    all_lines: list[str] = []
    for file_path in files:
        with file_path.open(encoding="utf-8", errors="replace") as log_file:
            all_lines.extend(log_file.readlines())
    result = analyze_lines(all_lines, threshold=threshold)
    result["files_scanned"] = len(files)
    write_csv_report(result["flagged_ips"], output_path)
    return result

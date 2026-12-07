# Security Login Activity Analyzer

A Python software-testing and log-analysis portfolio project. It processes **synthetic authentication events**, validates records, summarizes successful and failed logins by IPv4 address, flags addresses that meet a configurable failure threshold, and exports a CSV review report.

## Engineering and testing capabilities
- Python application development, command-line execution, and file I/O
- Input validation, error handling, and defensive programming
- Automated unit testing with Python `unittest`
- Tests for valid input, malformed records, invalid IP addresses, threshold boundaries, sorting, CSV output, and end-to-end processing
- Test data analysis, anomaly identification, and structured reporting
- Git/GitHub version control and continuous integration with GitHub Actions

## Project structure
```text
security-login-activity-analyzer/
├── .github/workflows/tests.yml
├── data/sample_auth.log
├── reports/                 # Generated CSV report
├── src/analyzer.py
├── src/main.py
├── tests/test_analyzer.py
└── README.md
```

## Requirements
- Python 3.10 or newer
- No third-party packages required

## Run
```bash
python src/main.py
```

Customize paths or threshold:
```bash
python src/main.py --input data/sample_auth.log --output reports/flagged_ips.csv --threshold 5
```

## Run automated tests
```bash
python -m unittest discover -s tests -v
```

The suite covers parsing, IPv4 validation, malformed records, success/failure counts, threshold boundaries, invalid thresholds, deterministic sorting, CSV report creation, and end-to-end file processing.

## Continuous integration
GitHub Actions runs the test suite on pushes and pull requests using Python 3.10, 3.11, and 3.12.

## Sample data and responsible use
All included log records are fabricated for demonstration. This project does not connect to a real identity provider, block network traffic, or establish that an IP address is malicious. A flagged address only indicates that its failed-login count met the configured threshold and should be reviewed with additional context.

## Skills demonstrated
Python, command-line applications, regular expressions, IPv4 input validation, file processing, exception handling, automated unit testing, test data analysis, CSV reporting, Git, GitHub, and CI workflows.

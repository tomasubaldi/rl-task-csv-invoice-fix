"""Command line entry point: python -m invoicer report <csv>."""
import argparse
import json
import sys

from .parser import read_rows
from .report import build_report


def main(argv=None):
    parser = argparse.ArgumentParser(prog="invoicer")
    sub = parser.add_subparsers(dest="cmd", required=True)
    report_cmd = sub.add_parser("report", help="print a JSON report for a CSV file")
    report_cmd.add_argument("csv_path")
    args = parser.parse_args(argv)

    try:
        report = build_report(read_rows(args.csv_path))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

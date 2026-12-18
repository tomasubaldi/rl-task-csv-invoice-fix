"""CSV parsing for the invoicer tool."""
import csv
from dataclasses import dataclass


@dataclass
class Row:
    date: str
    customer: str
    amount: float | None


def parse_amount(raw):
    if raw is None or raw.strip() == "":
        return None
    return float(raw)


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            yield Row(rec["date"], rec["customer"], parse_amount(rec["amount"]))

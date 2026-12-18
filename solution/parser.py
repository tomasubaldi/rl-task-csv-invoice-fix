"""CSV parsing for the invoicer tool."""
import csv
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

_STRIP = re.compile(r"[,\s$]")


@dataclass
class Row:
    date: str
    customer: str
    amount: Decimal | None


def parse_amount(raw):
    """Parse '1,250.50', '$99.90', '(300.00)', '-5' into a Decimal.

    Returns None for empty or whitespace-only input.
    """
    if raw is None or raw.strip() == "":
        return None
    text = raw.strip()
    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative = True
        text = text[1:-1]
    text = _STRIP.sub("", text)
    if text.startswith("-"):
        negative = True
        text = text[1:]
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"invalid amount: {raw!r}") from None
    if not value.is_finite() or text.startswith(("+", "-")):
        raise ValueError(f"invalid amount: {raw!r}")
    return -value if negative else value


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        for rec in csv.DictReader(fh):
            yield Row(rec["date"], rec["customer"], parse_amount(rec["amount"]))

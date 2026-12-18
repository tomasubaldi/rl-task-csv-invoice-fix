"""Aggregation of parsed rows into a per-customer report."""
from decimal import ROUND_HALF_UP, Decimal

_CENT = Decimal("0.01")


def _money(value):
    rounded = value.quantize(_CENT, rounding=ROUND_HALF_UP)
    if rounded == 0:
        rounded = abs(rounded)  # never print -0.00
    return format(rounded, "f")


def build_report(rows):
    totals = {}
    display = {}
    skipped = 0
    for row in rows:
        if row.amount is None:
            skipped += 1
            continue
        name = row.customer.strip()
        key = name.casefold()
        display.setdefault(key, name)
        totals[key] = totals.get(key, Decimal(0)) + row.amount
    grand = sum(totals.values(), Decimal(0))
    return {
        "customers": {display[key]: _money(totals[key]) for key in sorted(totals)},
        "grand_total": _money(grand),
        "skipped_rows": skipped,
    }

"""Aggregation of parsed rows into a per-customer report."""
from collections import defaultdict


def build_report(rows):
    totals = defaultdict(float)
    skipped = 0
    for row in rows:
        if row.amount is None:
            skipped += 1
            continue
        totals[row.customer] += row.amount
    grand = sum(totals.values())
    return {
        "customers": {name: f"{total:.2f}" for name, total in sorted(totals.items())},
        "grand_total": f"{grand:.2f}",
        "skipped_rows": skipped,
    }

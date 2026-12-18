The invoice report tool in `/app` crashes on our latest export:

```
$ cd /app && python -m invoicer report data/sample.csv
Traceback (most recent call last):
  File "/app/invoicer/__main__.py", line 17, in main
    report = build_report(read_rows(args.csv_path))
  File "/app/invoicer/report.py", line 8, in build_report
    for row in rows:
  File "/app/invoicer/parser.py", line 22, in read_rows
    yield Row(rec["date"], rec["customer"], parse_amount(rec["amount"]))
  File "/app/invoicer/parser.py", line 16, in parse_amount
    return float(raw)
ValueError: could not convert string to float: '1,250.50'
```

Fix the tool so `python -m invoicer report <csv>` behaves as follows. Do not edit
`data/sample.csv`: it is a real export and must keep working as it is.

1. Amounts may contain thousands separators (`1,250.50`), a leading `$`
   (`$99.90`), and accounting negatives in parentheses (`(300.00)`, `($5.00)`).
   A leading `-` is also a negative amount.
2. Rows with an empty or whitespace-only amount are skipped and counted in
   `skipped_rows`.
3. Customers are grouped ignoring case and surrounding whitespace. The name in the
   report is the first spelling seen, with surrounding whitespace removed. Customers
   are listed in case-insensitive alphabetical order.
4. All money values are strings with exactly two decimals. Use exact decimal
   arithmetic (no binary floats). Sum the exact amounts first, then round each
   total once, half away from zero (for example `2.675` becomes `2.68`). The
   output must never contain `-0.00`.
5. An amount that cannot be parsed makes the command exit with status 2 and print a
   one-line message starting with `error:` to stderr. No traceback.

The JSON printed to stdout keeps its current shape:
`{"customers": {...}, "grand_total": "...", "skipped_rows": N}`.

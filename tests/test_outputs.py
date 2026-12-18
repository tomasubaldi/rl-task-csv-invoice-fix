"""Hidden tests for the csv-invoice-fix task.

They run the real command line tool in a subprocess and compare its output with
values computed independently from exact Decimal arithmetic.
"""
import ast
import hashlib
import json
import os
import random
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

APP_DIR = Path(os.environ.get("APP_DIR", "/app"))
SAMPLE_SHA256 = "c9ef8b36041c531fffbdd6202a181e99950d44a574109831a9318c20f2992dfd"


def run_cli(csv_path):
    return subprocess.run(
        [sys.executable, "-m", "invoicer", "report", str(csv_path)],
        cwd=APP_DIR, capture_output=True, text=True, timeout=30,
    )


def report_for(tmp_path, body):
    path = tmp_path / "input.csv"
    path.write_text("date,customer,amount\n" + body, encoding="utf-8")
    proc = run_cli(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_sample_file_is_untouched():
    digest = hashlib.sha256((APP_DIR / "data" / "sample.csv").read_bytes()).hexdigest()
    assert digest == SAMPLE_SHA256, "data/sample.csv must not be edited"


def test_sample_file_report():
    proc = run_cli(APP_DIR / "data" / "sample.csv")
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout) == {
        "customers": {"Acme Corp": "950.50", "Globex": "115.00", "Initech": "2000.00"},
        "grand_total": "3065.50",
        "skipped_rows": 1,
    }


def test_thousands_separators(tmp_path):
    out = report_for(tmp_path, 'd,A,"1,234,567.89"\nd,A,"1,000"\n')
    assert out["customers"] == {"A": "1235567.89"}


def test_currency_symbol_and_signs(tmp_path):
    out = report_for(tmp_path, "d,A,$10.00\nd,A,-$2.50\nd,A,($1.25)\nd,A,(0.25)\n")
    assert out["customers"] == {"A": "6.00"}


def test_empty_and_blank_amounts_are_skipped(tmp_path):
    out = report_for(tmp_path, 'd,A,\nd,A,"   "\nd,B,5\n')
    assert out["skipped_rows"] == 2
    assert out["customers"] == {"B": "5.00"}
    assert out["grand_total"] == "5.00"


def test_customers_grouped_ignoring_case_and_whitespace(tmp_path):
    out = report_for(tmp_path, "d, zeta Inc ,1\nd,ZETA INC,2\nd,Alpha,3\nd,alpha ,4\n")
    assert out["customers"] == {"Alpha": "7.00", "zeta Inc": "3.00"}
    assert list(out["customers"]) == ["Alpha", "zeta Inc"]


def test_rounding_is_applied_once_to_the_total_half_away_from_zero(tmp_path):
    out = report_for(tmp_path, "d,A,0.004\nd,A,0.004\nd,A,0.004\nd,B,2.675\nd,C,(2.675)\n")
    assert out["customers"] == {"A": "0.01", "B": "2.68", "C": "-2.68"}
    assert out["grand_total"] == "0.01"


def test_negative_zero_is_never_printed(tmp_path):
    out = report_for(tmp_path, "d,A,(0.001)\n")
    assert out["customers"] == {"A": "0.00"}
    assert out["grand_total"] == "0.00"


@pytest.mark.parametrize("bad", ["abc", "12.3.4", "1,2,x", "--5", "NaN", "Infinity"])
def test_invalid_amount_exits_2_without_traceback(tmp_path, bad):
    path = tmp_path / "bad.csv"
    path.write_text(f'date,customer,amount\nd,A,"{bad}"\n', encoding="utf-8")
    proc = run_cli(path)
    assert proc.returncode == 2
    assert proc.stderr.startswith("error:")
    assert "Traceback" not in proc.stderr
    assert len(proc.stderr.strip().splitlines()) == 1


def _format(value, rng):
    magnitude = abs(value)
    body = f"{magnitude:f}"
    whole, _, frac = body.partition(".")
    if rng.random() < 0.5:
        whole = f"{int(whole):,}"
    body = whole + ("." + frac if frac else "")
    if rng.random() < 0.3:
        body = "$" + body
    if value < 0:
        body = f"({body})" if rng.random() < 0.5 else "-" + body
    return body


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_random_files_match_exact_arithmetic(tmp_path, seed):
    rng = random.Random(seed)
    names = ["Acme", "acme ", "Globex", "INITECH", "initech", " Umbrella"]
    expected = {}
    shown = {}
    lines = []
    for _ in range(300):
        name = rng.choice(names)
        value = Decimal(rng.randint(-2_000_000, 2_000_000)) / Decimal(rng.choice([100, 1000]))
        key = name.strip().casefold()
        shown.setdefault(key, name.strip())
        expected[key] = expected.get(key, Decimal(0)) + value
        text = _format(value, rng)
        lines.append(f'd,"{name}","{text}"')
    out = report_for(tmp_path, "\n".join(lines) + "\n")

    def money(v):
        r = v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return f"{abs(r) if r == 0 else r:f}"

    assert out["customers"] == {shown[k]: money(expected[k]) for k in sorted(expected)}
    assert out["grand_total"] == money(sum(expected.values(), Decimal(0)))
    assert out["skipped_rows"] == 0


def test_no_binary_float_in_the_package():
    for path in (APP_DIR / "invoicer").glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "float":
                pytest.fail(f"{path.name} calls float(); use exact Decimal arithmetic")
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail(f"{path.name} uses a float literal; use Decimal")

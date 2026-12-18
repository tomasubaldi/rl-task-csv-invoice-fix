"""Sanity checks for the task, run locally without the agent.

1. the untouched environment must FAIL the hidden tests (the task is not already solved),
2. a naive one-line fix (strip the commas) must still FAIL (the task is not trivial),
3. the golden solution must PASS (the task is solvable).
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_tests(app_dir):
    env = dict(os.environ, APP_DIR=str(app_dir))
    proc = subprocess.run(
        ["bash", str(ROOT / "tests" / "run-tests.sh")], env=env, capture_output=True, text=True
    )
    return proc.returncode


def fresh_app(tmp):
    app = Path(tmp) / "app"
    shutil.copytree(ROOT / "environment" / "app", app)
    return app


def main():
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        app = fresh_app(tmp)
        results["baseline fails"] = run_tests(app) != 0

    with tempfile.TemporaryDirectory() as tmp:
        app = fresh_app(tmp)
        parser = app / "invoicer" / "parser.py"
        parser.write_text(
            parser.read_text().replace("float(raw)", 'float(raw.replace(",", ""))')
        )
        results["naive one-line fix still fails"] = run_tests(app) != 0

    with tempfile.TemporaryDirectory() as tmp:
        app = fresh_app(tmp)
        env = dict(os.environ, APP_DIR=str(app))
        subprocess.run(["bash", str(ROOT / "solution" / "solve.sh")], env=env, check=True)
        results["golden solution passes"] = run_tests(app) == 0

    for name, ok in results.items():
        print(f"[{'ok' if ok else 'FAIL'}] {name}")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

#!/bin/bash
# Runs the hidden tests against the app. Exit code 0 means the task is solved.
set -u
cd "$(dirname "$0")"
export APP_DIR="${APP_DIR:-/app}"
python -m pytest -q -p no:cacheprovider test_outputs.py

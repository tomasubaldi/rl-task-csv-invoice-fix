#!/bin/bash
# Reference ("golden") solution: overwrite the three buggy modules with the fixed ones.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
APP_DIR="${APP_DIR:-/app}"
cp "$SRC/parser.py" "$APP_DIR/invoicer/parser.py"
cp "$SRC/report.py" "$APP_DIR/invoicer/report.py"
cp "$SRC/__main__.py" "$APP_DIR/invoicer/__main__.py"

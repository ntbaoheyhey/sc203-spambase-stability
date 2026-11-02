#!/bin/sh
set -u
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python}
mkdir -p .qa
make test PYTHON="$PYTHON" > .qa/final_test.log 2>&1
make reproduce PYTHON="$PYTHON" > .qa/final_reproduce.log 2>&1
"$PYTHON" scripts/final_check.py

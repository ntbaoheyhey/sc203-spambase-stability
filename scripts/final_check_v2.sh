#!/bin/sh
set -u
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python}
mkdir -p .qa
test_rc=0
make test PYTHON="$PYTHON" > .qa/final_test.log 2>&1 || test_rc=$?
reproduce_rc=0
make reproduce PYTHON="$PYTHON" > .qa/final_reproduce.log 2>&1 || reproduce_rc=$?
"$PYTHON" scripts/final_check_v2.py --test-exit-code "$test_rc" --reproduce-exit-code "$reproduce_rc"

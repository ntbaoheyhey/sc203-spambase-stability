#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python}
exec "$PYTHON" scripts/final_check.py "$@"

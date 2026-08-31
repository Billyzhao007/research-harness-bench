#!/usr/bin/env bash
# Nightly polish wrapper (GMT+8 21:00-09:00)
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=.
[ -f .env ] && set -a && source .env && set +a

mkdir -p results
exec python scripts/nightly_polish.py "$@"

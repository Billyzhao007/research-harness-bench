#!/usr/bin/env bash
# Eval-only Night 1: GLM-5.2 dev + test (no LLM data enhance — zero API except run_eval)
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=.
export RHB_TOKEN_ENFORCE=1
export RHB_FAST=0

DATA_DIR="${RHB_DATA_DIR:-data}"
if [[ -f data/v2/dev/tasks.jsonl ]]; then
  DATA_DIR="${RHB_DATA_DIR:-data/v2}"
fi

python scripts/token_status.py

echo "=== Night1 Step1: GLM-5.2 dev (reference, structured) ==="
python run_eval.py --split dev --model GLM-5.2 --evidence-store structured --data-dir "$DATA_DIR"

echo "=== Night1 Step2: GLM-5.2 test (reference, structured) ==="
python run_eval.py --split test --model GLM-5.2 --evidence-store structured --data-dir "$DATA_DIR"

python scripts/generate_leaderboard.py || true
python scripts/generate_reports.py --split dev --data-dir "$DATA_DIR" || true
python scripts/generate_reports.py --split test --data-dir "$DATA_DIR" || true
python scripts/token_status.py
echo "Night1 done."

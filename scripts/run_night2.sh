#!/usr/bin/env bash
# API Night 2: 2026-09-01 21:00 – 2026-09-02 09:00 GMT+8
# Second model + minimal vs reference ablation on test
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=.
export RHB_TOKEN_ENFORCE=1
export RHB_FAST=0

MODEL2="${RHB_NIGHT2_MODEL:-GLM-5.2[1M]}"
DATA_DIR=data
if [[ -f data/enhanced/dev/tasks.jsonl ]]; then
  DATA_DIR=data/enhanced
fi

python scripts/token_status.py

echo "=== Night2 Step1: second model dev ($MODEL2) ==="
python run_eval.py --split dev --model "$MODEL2" --evidence-store structured --data-dir "$DATA_DIR"

echo "=== Night2 Step2: reference test ==="
python run_eval.py --split test --model GLM-5.2 --harness reference --evidence-store structured --data-dir "$DATA_DIR"

echo "=== Night2 Step3: minimal test ==="
python run_eval.py --split test --model GLM-5.2 --harness minimal --data-dir "$DATA_DIR"

python scripts/run_factorial.py --analyze-only --results-root results --out docs/factorial_results.md
python scripts/generate_leaderboard.py || true
python scripts/generate_reports.py --split test --data-dir "$DATA_DIR" || true
python scripts/token_status.py
echo "Night2 done."

#!/usr/bin/env bash
# API Night 1: 2026-08-31 21:00 – 2026-09-01 09:00 GMT+8
# Enhance ≤12 + GLM-5.2 dev + GLM-5.2 test (full harness)
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=.
export RHB_TOKEN_ENFORCE=1
export RHB_FAST=0

python scripts/token_status.py

echo "=== Night1 Step1: enhance ≤12 ==="
python scripts/enhance_abstracts.py --max-llm 12 --split-tasks --output-dir data/enhanced_partial \
  || echo "WARN: enhance step failed/skipped"

if [[ -d data/enhanced_partial ]]; then
  python scripts/merge_enhanced.py --enhanced-dir data/enhanced_partial --output-dir data/enhanced --split dev || true
  python scripts/merge_enhanced.py --enhanced-dir data/enhanced_partial --output-dir data/enhanced --split test || true
fi

DATA_DIR=data
if [[ -f data/enhanced/dev/tasks.jsonl ]]; then
  DATA_DIR=data/enhanced
fi

echo "=== Night1 Step2: GLM-5.2 dev ==="
python run_eval.py --split dev --model GLM-5.2 --evidence-store structured --data-dir "$DATA_DIR"

echo "=== Night1 Step3: GLM-5.2 test ==="
python run_eval.py --split test --model GLM-5.2 --evidence-store structured --data-dir "$DATA_DIR"

python scripts/generate_leaderboard.py || true
python scripts/generate_reports.py --split test --data-dir "$DATA_DIR" || true
python scripts/token_status.py
echo "Night1 done."

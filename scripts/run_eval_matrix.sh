#!/usr/bin/env bash
# Multi-model × harness eval matrix (API only). Run in tmux on ONE machine.
#
# Env:
#   RHB_ANCHOR_MODEL   — anchor for dev+test + ablations (default: first in RHB_EVAL_MODELS)
#   RHB_EVAL_MODELS    — space-separated; all get test/reference/structured
#   RHB_DATA_DIR       — default data/v2 if present
#
# Example:
#   export RHB_EVAL_MODELS="DeepSeek-V3.2 GLM-4-Flash Qwen3-32B"
#   export RHB_ANCHOR_MODEL="DeepSeek-V3.2"
#   bash scripts/run_eval_matrix.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=.
export RHB_TOKEN_ENFORCE=1
export RHB_FAST=0

DATA_DIR="${RHB_DATA_DIR:-data}"
if [[ -f data/v2/dev/tasks.jsonl ]]; then
  DATA_DIR="${RHB_DATA_DIR:-data/v2}"
fi

MODELS="${RHB_EVAL_MODELS:-${RHB_ANCHOR_MODEL:-GLM-5.2}}"
ANCHOR="${RHB_ANCHOR_MODEL:-$(echo "$MODELS" | awk '{print $1}')}"
N_TEST=$(echo "$MODELS" | wc -w | tr -d ' ')

python scripts/token_status.py
python scripts/token_budget_report.py --models-dev 1 --models-test "$N_TEST"

slug() { echo "$1" | tr '/[]' '___'; }

run_one() {
  local split=$1 model=$2 harness=$3 store=$4 rid=$5
  echo "--- run_id=$rid model=$model harness=$harness store=$store split=$split ---"
  python run_eval.py \
    --split "$split" \
    --model "$model" \
    --harness "$harness" \
    --evidence-store "$store" \
    --data-dir "$DATA_DIR" \
    --run-id "$rid"
}

# Phase A: anchor full profile
run_one dev  "$ANCHOR" reference structured "$(slug "$ANCHOR")_dev_ref_struct"
run_one test "$ANCHOR" reference structured "$(slug "$ANCHOR")_test_ref_struct"

# Phase B: harness ablations (anchor, test)
run_one test "$ANCHOR" minimal   inline "$(slug "$ANCHOR")_test_min_inline"
run_one test "$ANCHOR" reference inline "$(slug "$ANCHOR")_test_ref_inline"

# Phase C: cross-model test (reference/structured)
for m in $MODELS; do
  [[ "$m" == "$ANCHOR" ]] && continue
  run_one test "$m" reference structured "$(slug "$m")_test_ref_struct"
done

python scripts/run_factorial.py --analyze-only --results-root results/runs --out docs/factorial_results.md || true
python scripts/generate_leaderboard.py || true
python scripts/usage_report.py --out results/usage_report.json
python scripts/token_status.py
echo "Matrix done. See results/runs/*/run_manifest.json and results/usage_report.json"

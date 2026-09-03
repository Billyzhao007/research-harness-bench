#!/usr/bin/env bash
# Local dev gate — zero external API. Run after every Cursor change.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=.
export RHB_MOCK=1

echo "== pytest =="
if command -v uv >/dev/null 2>&1; then
  uv run pytest -q
else
  python -m pytest -q
fi

echo "== adversarial grader probe =="
python scripts/adversarial_grader_probe.py

echo "== mock eval dev (full 27) =="
python run_eval.py --mock --split dev --model mock-model --evidence-store structured

echo "== mock eval test minimal =="
python run_eval.py --mock --split test --model mock-model --harness minimal --limit 9

echo "== factorial analyze (offline) =="
python scripts/run_factorial.py --analyze-only || true

echo "== data validate sample =="
python scripts/curate_arxiv.py --no-arxiv --output /tmp/rhb_gold_check.jsonl
python -c "
from rhb.tasks.loader import load_tasks
from rhb.synth.validate import validate_task
tasks = load_tasks('/tmp/rhb_gold_check.jsonl')
errs = [e for t in tasks for e in validate_task(t)]
assert not errs, errs[:3]
print(f'validated {len(tasks)} tasks OK')
"

echo "== human eval prep (offline) =="
python scripts/prepare_human_eval.py

echo "== calibrate grader placeholder =="
python scripts/calibrate_grader.py

echo "== token ledger (should not grow during dev_check) =="
python scripts/token_status.py

echo ""
echo "dev_check: ALL PASSED (zero API)"

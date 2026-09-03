#!/usr/bin/env python3
"""
Nightly eval runner — GMT+8 21:00–09:00, token-budget aware.

Eval only (no LLM data enhance). Default: 1 model, test split.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
TZ = ZoneInfo("Asia/Shanghai")

# Rough estimates for planning (bidirectional tokens per unit)
EST_EVAL_TASK_FAST = 15_000
EST_EVAL_TASK_FULL = 40_000


def in_nightly_window(now: datetime | None = None) -> bool:
    now = now or datetime.now(TZ)
    t = now.time()
    return t >= time(21, 0) or t < time(9, 0)


def run(cmd: list[str], extra_env: dict[str, str] | None = None) -> None:
    full_env = os.environ.copy()
    full_env["PYTHONPATH"] = str(ROOT)
    full_env.setdefault("RHB_TOKEN_ENFORCE", "1")
    if extra_env:
        full_env.update(extra_env)
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT, env=full_env)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--enhance-max",
        type=int,
        default=0,
        help="Deprecated: LLM enhance calls (default 0 — use curate_arxiv offline instead)",
    )
    parser.add_argument(
        "--eval-limit", type=int, default=9, help="Max eval tasks per model (default 9=test)"
    )
    parser.add_argument("--split", default="test")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument(
        "--models", nargs="*", default=None, help="Override models (default: first from env)"
    )
    parser.add_argument(
        "--fast", action="store_true", default=True, help="Use RHB_FAST=1 (fewer API steps)"
    )
    args = parser.parse_args()

    if not args.force and not in_nightly_window():
        print("Outside nightly window (GMT+8 21:00-09:00). Use --force to override.")
        sys.exit(0)

    py = sys.executable
    log: dict = {"started_at": datetime.now(TZ).isoformat(), "steps": []}

    # Show budget before starting
    run([py, "scripts/token_status.py"])

    from rhb.token_budget import load_ledger

    ledger = load_ledger()
    planned = args.eval_limit * (EST_EVAL_TASK_FAST if args.fast else EST_EVAL_TASK_FULL)
    if args.enhance_max > 0:
        planned += args.enhance_max * 12_000
    print(f"Planned usage ~{planned:,} tokens | remaining {ledger.remaining:,}")
    if planned > ledger.remaining:
        print("WARNING: planned usage exceeds remaining budget; reducing scope.")
        args.enhance_max = min(args.enhance_max, max(0, ledger.remaining // 12_000))
        args.eval_limit = min(args.eval_limit, max(1, ledger.remaining // EST_EVAL_TASK_FAST))

    fast_env = {"RHB_FAST": "1"} if args.fast else {}

    # Step 1 (optional, deprecated): LLM enhance — default off
    if args.enhance_max > 0:
        print("WARN: --enhance-max > 0 is deprecated; prefer scripts/curate_arxiv.py (offline)")
        try:
            run(
                [
                    py,
                    "scripts/enhance_abstracts.py",
                    "--max-llm",
                    str(args.enhance_max),
                    "--split-tasks",
                    "--output-dir",
                    "data/enhanced_partial",
                ],
                extra_env=fast_env,
            )
            run(
                [
                    py,
                    "scripts/merge_enhanced.py",
                    "--enhanced-dir",
                    "data/enhanced_partial",
                    "--output-dir",
                    "data/enhanced",
                ]
            )
            args.data_dir = "data/enhanced"
            log["steps"].append({"enhance": f"ok (max={args.enhance_max})"})
        except subprocess.CalledProcessError as exc:
            log["steps"].append({"enhance": f"failed: {exc}"})

    # Step 2: single-model eval (never parallel)
    models = args.models or [os.getenv("RHB_BASELINE_MODELS", "GLM-5.2").split()[0]]
    for model in models:
        model = model.strip()
        if not model:
            continue
        ledger = load_ledger()
        if ledger.remaining < EST_EVAL_TASK_FAST:
            print(f"Skipping eval for {model}: insufficient token budget")
            break
        try:
            run(
                [
                    py,
                    "run_eval.py",
                    "--split",
                    args.split,
                    "--model",
                    model,
                    "--data-dir",
                    args.data_dir,
                    "--limit",
                    str(args.eval_limit),
                    "--evidence-store",
                    "inline" if args.fast else "structured",
                ],
                extra_env=fast_env,
            )
            log["steps"].append({"eval": model, "status": "ok", "limit": args.eval_limit})
        except subprocess.CalledProcessError as exc:
            log["steps"].append({"eval": model, "status": f"failed: {exc}"})
            break  # stop on failure to avoid burning tokens

    # Step 3: reports
    try:
        run([py, "scripts/generate_leaderboard.py"])
        run([py, "scripts/generate_reports.py", "--split", args.split, "--data-dir", args.data_dir])
    except subprocess.CalledProcessError as exc:
        log["steps"].append({"reports": f"failed: {exc}"})

    run([py, "scripts/token_status.py"])

    log["finished_at"] = datetime.now(TZ).isoformat()
    log_path = ROOT / "results" / "nightly_log.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(f"Nightly polish complete -> {log_path}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run baseline evaluations for multiple models."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", default="dev")
    parser.add_argument(
        "--models",
        nargs="+",
        default=["mock-gpt-4o-mini", "mock-claude-3-5-sonnet", "mock-deepseek-v3"],
    )
    parser.add_argument("--mock", action="store_true", help="Use mock responses (default)")
    parser.add_argument("--real", action="store_true", help="Use real API — must be explicit")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    try:
        from rhb.config import load_dotenv as _ld

        _ld()
    except ImportError:
        pass

    models = args.models
    if os.getenv("RHB_BASELINE_MODELS") and args.models == [
        "mock-gpt-4o-mini",
        "mock-claude-3-5-sonnet",
        "mock-deepseek-v3",
    ]:
        models = os.getenv("RHB_BASELINE_MODELS", "").split()

    # Default mock always; API only when --real is passed explicitly
    use_mock = not args.real
    if args.mock:
        use_mock = True

    for model in models:
        cmd = [
            sys.executable,
            str(root / "run_eval.py"),
            "--split",
            args.split,
            "--model",
            model,
            "--output-dir",
            str(root / "results"),
            "--evidence-store",
            "structured",
        ]
        if use_mock:
            cmd.append("--mock")
        print("Running:", " ".join(cmd))
        env = os.environ.copy()
        env["PYTHONPATH"] = str(root)
        subprocess.run(cmd, check=True, cwd=root, env=env)

    # aggregate summary
    summary = []
    for model in models:
        result_path = root / "results" / args.split / model.replace("/", "_") / "results.json"
        if not result_path.exists():
            continue
        rows = json.loads(result_path.read_text(encoding="utf-8"))
        if not rows:
            continue
        avg = sum(r["scores"]["overall"] for r in rows) / len(rows)
        summary.append({"model": model, "tasks": len(rows), "overall": round(avg, 4)})

    out = root / "results" / f"baseline_{args.split}.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Baseline summary -> {out}")


if __name__ == "__main__":
    main()

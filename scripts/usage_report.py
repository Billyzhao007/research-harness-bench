#!/usr/bin/env python3
"""Aggregate token usage from ledger + run traces (by model / run_id)."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from rhb.config import load_dotenv
from rhb.token_budget import LEDGER_PATH

load_dotenv()
ROOT = Path(__file__).resolve().parents[1]


def _from_ledger() -> dict[str, int]:
    by_model: dict[str, int] = defaultdict(int)
    by_source: dict[str, int] = defaultdict(int)
    if not LEDGER_PATH.exists():
        return {"by_model": dict(by_model), "by_source": dict(by_source), "total": 0}
    data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    for ev in data.get("events", []):
        tok = int(ev.get("tokens", 0))
        by_source[ev.get("source", "?")] += tok
        detail = ev.get("detail", "")
        m = re.search(r"model=([^\s,]+)", detail)
        if m:
            by_model[m.group(1)] += tok
        elif detail and not detail.startswith("model="):
            by_model[detail] += tok
    return {
        "by_model": dict(sorted(by_model.items(), key=lambda x: -x[1])),
        "by_source": dict(sorted(by_source.items(), key=lambda x: -x[1])),
        "total": int(data.get("used", 0)),
        "calls": int(data.get("calls", 0)),
        "budget": int(data.get("budget", 0)),
        "remaining": int(data.get("remaining", 0)),
    }


def _from_runs(runs_dir: Path) -> list[dict]:
    rows: list[dict] = []
    if not runs_dir.exists():
        return rows
    for run_dir in sorted(runs_dir.iterdir()):
        if not run_dir.is_dir():
            continue
        manifest = run_dir / "run_manifest.json"
        results = run_dir / "results.json"
        traces = run_dir / "traces.jsonl"
        model = run_id = None
        split = None
        tokens = 0
        tasks = 0
        if manifest.exists():
            m = json.loads(manifest.read_text(encoding="utf-8"))
            run_id = run_dir.name
            model = m.get("run", {}).get("model")
            split = m.get("run", {}).get("split")
        if traces.exists():
            for line in traces.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                row = json.loads(line)
                trace = row.get("trace", row)
                tokens += int(trace.get("total_tokens", 0))
                tasks += 1
        if results.exists() and not tasks:
            tasks = len(json.loads(results.read_text(encoding="utf-8")))
        rows.append(
            {
                "run_id": run_id or run_dir.name,
                "model": model,
                "split": split,
                "tasks": tasks,
                "tokens_trace": tokens,
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="RHB token usage report")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--runs-dir", default="results/runs")
    parser.add_argument("--out", default="results/usage_report.json")
    args = parser.parse_args()

    ledger = _from_ledger()
    runs = _from_runs(ROOT / args.runs_dir)
    report = {
        "ledger": ledger,
        "runs": runs,
        "runs_total_tokens": sum(r["tokens_trace"] for r in runs),
    }

    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    print("=== Token Usage Report ===")
    print(
        f"Ledger total: {ledger['total']:,} / budget {ledger.get('budget', 0):,}  "
        f"calls={ledger.get('calls', 0)}"
    )
    if ledger["by_model"]:
        print("\nBy model (ledger):")
        for m, t in ledger["by_model"].items():
            print(f"  {m}: {t:,}")
    if ledger["by_source"]:
        print("\nBy source (ledger):")
        for s, t in ledger["by_source"].items():
            print(f"  {s}: {t:,}")
    if runs:
        print("\nBy run (trace totals):")
        for r in runs:
            print(
                f"  {r['run_id']}: model={r['model']} split={r['split']} "
                f"tasks={r['tasks']} tokens={r['tokens_trace']:,}"
            )
        print(f"\nRuns sum: {report['runs_total_tokens']:,}")
    print(f"\nWrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

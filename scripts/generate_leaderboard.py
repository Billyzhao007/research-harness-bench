#!/usr/bin/env python3
"""Generate leaderboard.md from baseline results."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


METRICS = [
    "overall",
    "task_success",
    "evidence_grounding",
    "branch_utility",
    "step_efficiency",
    "trace_completeness",
]


def aggregate_runs(runs_dir: Path, split: str) -> list[dict]:
    """Aggregate from results/runs/{run_id}/results.json (matrix layout)."""
    if not runs_dir.exists():
        return []
    suffix = f"_{split}_ref_struct"
    rows: list[dict] = []
    for run_dir in sorted(runs_dir.iterdir()):
        if not run_dir.is_dir() or run_dir.name.startswith("smoke"):
            continue
        if not run_dir.name.endswith(suffix):
            continue
        result_file = run_dir / "results.json"
        if not result_file.exists():
            continue
        data = json.loads(result_file.read_text(encoding="utf-8"))
        if not data:
            continue
        name = data[0].get("model", run_dir.name)
        if name.startswith("mock") or "mock-" in name.lower():
            continue
        agg = {m: 0.0 for m in METRICS}
        for item in data:
            for m in METRICS:
                agg[m] += item["scores"][m]
        n = len(data)
        row = {"model": name, "tasks": n}
        for m in METRICS:
            row[m] = round(agg[m] / n, 4)
        rows.append(row)
    rows.sort(key=lambda r: r["overall"], reverse=True)
    return rows


def aggregate(results_dir: Path, split: str) -> list[dict]:
    runs_rows = aggregate_runs(results_dir / "runs", split)
    if runs_rows:
        return runs_rows

    summary_path = results_dir / f"baseline_{split}.json"
    split_dir = results_dir / split
    rows: list[dict] = []

    if split_dir.exists():
        for model_dir in sorted(split_dir.iterdir()):
            if not model_dir.is_dir():
                continue
            name = model_dir.name
            # 假数字原则：排除 mock / 占位模型
            if name.startswith("mock") or "mock-" in name.lower():
                continue
            result_file = model_dir / "results.json"
            if not result_file.exists():
                continue
            data = json.loads(result_file.read_text(encoding="utf-8"))
            if not data:
                continue
            agg = {m: 0.0 for m in METRICS}
            for item in data:
                for m in METRICS:
                    agg[m] += item["scores"][m]
            n = len(data)
            row = {"model": name, "tasks": n}
            for m in METRICS:
                row[m] = round(agg[m] / n, 4)
            rows.append(row)

    if rows:
        rows.sort(key=lambda r: r["overall"], reverse=True)
        return rows

    if summary_path.exists():
        raw = json.loads(summary_path.read_text(encoding="utf-8"))
        return [
            r
            for r in raw
            if not str(r.get("model", "")).startswith("mock")
            and "mock-" not in str(r.get("model", "")).lower()
        ]

    return []


def to_markdown(rows: list[dict], split: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# ResearchHarness-Bench Leaderboard",
        "",
        f"> Auto-generated at {ts} | split=`{split}` | harness=`reference`",
        "",
        "| Rank | Model | Tasks | Overall | Task Success | Evidence | Branch | Efficiency | Trace |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    if not rows:
        lines.append("| — | *(no real model results yet)* | — | — | — | — | — | — | — |")
    for i, row in enumerate(rows, start=1):
        lines.append(
            f"| {i} | {row['model']} | {row['tasks']} | {row['overall']:.3f} | "
            f"{row['task_success']:.3f} | {row['evidence_grounding']:.3f} | "
            f"{row['branch_utility']:.3f} | {row['step_efficiency']:.3f} | "
            f"{row['trace_completeness']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Mock / placeholder models are **excluded** (假数字原则：要么做真要么删掉).",
            "- Regenerate after live runs: `uv run python scripts/generate_leaderboard.py`.",
            "- Prefer `test` split for reported numbers; `dev` is for iteration.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    # Prefer test (reported) then fall back to dev
    rows = aggregate(root / "results", "test")
    split = "test"
    if not rows:
        rows = aggregate(root / "results", "dev")
        split = "dev"
    md = to_markdown(rows, split)
    out = root / "leaderboard.md"
    out.write_text(md, encoding="utf-8")
    print(f"Wrote {out} | split={split} | rows={len(rows)}")


if __name__ == "__main__":
    main()

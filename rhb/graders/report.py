from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from rhb.tasks.schema import EvalResult

METRICS = [
    "overall",
    "task_success",
    "evidence_grounding",
    "branch_utility",
    "step_efficiency",
    "trace_completeness",
]


def load_results(path: Path) -> list[EvalResult]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [EvalResult.model_validate(r) for r in data]


def aggregate_by_capability(
    results: list[EvalResult], task_capability: dict[str, str]
) -> dict[str, dict[str, float]]:
    buckets: dict[str, list[EvalResult]] = defaultdict(list)
    for r in results:
        cap = task_capability.get(r.task_id, "unknown")
        buckets[cap].append(r)

    summary: dict[str, dict[str, float]] = {}
    for cap, rows in buckets.items():
        summary[cap] = {m: sum(getattr(r.scores, m) for r in rows) / len(rows) for m in METRICS}
        summary[cap]["count"] = len(rows)
        summary[cap]["pass_rate"] = sum(1 for r in rows if r.passed) / len(rows)
    return summary


def aggregate_by_difficulty(
    results: list[EvalResult], task_difficulty: dict[str, str]
) -> dict[str, dict[str, float]]:
    buckets: dict[str, list[EvalResult]] = defaultdict(list)
    for r in results:
        buckets[task_difficulty.get(r.task_id, "unknown")].append(r)
    return {
        diff: {
            **{m: sum(getattr(r.scores, m) for r in rows) / len(rows) for m in METRICS},
            "count": len(rows),
            "pass_rate": sum(1 for r in rows if r.passed) / len(rows),
        }
        for diff, rows in buckets.items()
    }


def write_report(
    results: list[EvalResult],
    task_meta: dict[str, dict[str, str]],
    output_path: Path,
    *,
    model: str,
    harness: str,
) -> None:
    task_capability = {
        tid: meta.get("capability_tag", "unknown") for tid, meta in task_meta.items()
    }
    task_difficulty = {tid: meta.get("difficulty", "unknown") for tid, meta in task_meta.items()}

    by_cap = aggregate_by_capability(results, task_capability)
    by_diff = aggregate_by_difficulty(results, task_difficulty)
    overall = {
        m: sum(getattr(r.scores, m) for r in results) / max(len(results), 1) for m in METRICS
    }

    lines = [
        f"# Evaluation Report: {model}",
        "",
        f"- Harness: `{harness}`",
        f"- Tasks: {len(results)}",
        f"- Overall: **{overall['overall']:.3f}**",
        f"- Pass rate (>=0.6): {sum(1 for r in results if r.passed) / max(len(results), 1):.1%}",
        "",
        "## By Capability",
        "",
        "| Capability | Count | Overall | Task | Evidence | Branch | Efficiency | Trace | Pass |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cap, s in sorted(by_cap.items()):
        lines.append(
            f"| {cap} | {int(s['count'])} | {s['overall']:.3f} | {s['task_success']:.3f} | "
            f"{s['evidence_grounding']:.3f} | {s['branch_utility']:.3f} | "
            f"{s['step_efficiency']:.3f} | {s['trace_completeness']:.3f} | "
            f"{s['pass_rate']:.0%} |"
        )

    lines.extend(
        [
            "",
            "## By Difficulty",
            "",
            "| Difficulty | Count | Overall | Pass |",
            "|---|---:|---:|---:|",
        ]
    )
    for diff, s in sorted(by_diff.items()):
        lines.append(f"| {diff} | {int(s['count'])} | {s['overall']:.3f} | {s['pass_rate']:.0%} |")

    failures = [r for r in results if not r.passed]
    if failures:
        lines.extend(["", "## Failed Tasks", ""])
        for r in sorted(failures, key=lambda x: x.scores.overall)[:10]:
            lines.append(f"- `{r.task_id}`: {r.scores.overall:.3f}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

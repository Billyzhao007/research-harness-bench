#!/usr/bin/env python3
"""Mine failure taxonomy from traces.jsonl (offline)."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from rhb.graders.rule import grade_task, parse_artifact
from rhb.tasks.loader import load_tasks
from rhb.tasks.schema import HarnessConfig, TaskTrace, TraceStep


def load_traces(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--traces", required=True)
    parser.add_argument("--tasks", default="data/test/tasks.jsonl")
    parser.add_argument("--out", default="docs/analysis/failure_taxonomy.md")
    args = parser.parse_args()

    tasks = {t.task_id: t for t in load_tasks(Path(args.tasks))}
    traces = load_traces(Path(args.traces))
    buckets: Counter[str] = Counter()
    by_cap: dict[str, list[str]] = defaultdict(list)

    for row in traces:
        tid = row.get("task_id", "")
        task = tasks.get(tid)
        if not task:
            continue
        artifact = parse_artifact(row.get("artifact", {}).get("raw_response", "") if isinstance(row.get("artifact"), dict) else "")
        if isinstance(row.get("artifact"), dict):
            # rebuild from dumped artifact if present
            from rhb.tasks.schema import TaskArtifact

            artifact = TaskArtifact.model_validate(row["artifact"])
        steps = [TraceStep.model_validate(s) for s in row.get("steps", [])]
        cfg = HarnessConfig.model_validate(row["config"]) if row.get("config") else HarnessConfig()
        trace = TaskTrace(
            task_id=tid,
            model=row.get("model", ""),
            harness=row.get("harness", ""),
            config=cfg,
            steps=steps,
            artifact=artifact,
            total_tokens=row.get("total_tokens", 0),
            total_steps=row.get("total_steps", len(steps)),
        )
        scores = grade_task(task, trace)
        tags = []
        if scores.task_success < 0.5:
            tags.append("low_task_success")
        if scores.evidence_grounding < 0.5 and task.oracle.evidence_ids:
            tags.append("weak_grounding")
        if task.capability_tag.value == "HypothesisFork" and scores.branch_utility < 0.4:
            tags.append("low_branch_utility")
        if not artifact.structured:
            tags.append("invalid_json")
        if not tags and scores.overall < 0.6:
            tags.append("borderline_fail")
        if not tags:
            tags.append("pass_ok")
        for t in tags:
            buckets[t] += 1
        by_cap[task.capability_tag.value].append(f"{tid}:{','.join(tags)} overall={scores.overall:.2f}")

    lines = ["# Failure Taxonomy", "", "## Counts", ""]
    for k, v in buckets.most_common():
        lines.append(f"- `{k}`: {v}")
    lines += ["", "## By capability", ""]
    for cap, items in by_cap.items():
        lines.append(f"### {cap}")
        for it in items[:20]:
            lines.append(f"- {it}")
        lines.append("")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()

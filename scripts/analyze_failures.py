#!/usr/bin/env python3
"""Mine failure taxonomy from traces.jsonl (offline)."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from rhb.graders.rule import grade_task, parse_artifact
from rhb.tasks.loader import load_tasks
from rhb.tasks.schema import HarnessConfig, TaskArtifact, TaskTrace, TraceStep


def load_traces(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _trace_from_row(row: dict) -> TaskTrace:
    t = row.get("trace", row)
    cfg = HarnessConfig.model_validate(t.get("config") or {})
    steps = [TraceStep.model_validate(s) for s in (t.get("steps") or [])]
    art_raw = t.get("artifact") or {}
    if isinstance(art_raw, dict) and art_raw.get("raw_response"):
        artifact = (
            TaskArtifact.model_validate(art_raw)
            if "structured" in art_raw
            else parse_artifact(art_raw["raw_response"])
        )
        if not isinstance(artifact, TaskArtifact):
            artifact = parse_artifact(str(art_raw.get("raw_response", "")))
    else:
        raw = ""
        for s in reversed(steps):
            if s.output:
                raw = s.output
                break
        artifact = parse_artifact(raw)
    return TaskTrace(
        task_id=t["task_id"],
        model=t.get("model", "unknown"),
        harness=t.get("harness", "reference"),
        config=cfg,
        steps=steps,
        artifact=artifact,
        total_tokens=int(t.get("total_tokens") or 0),
        total_steps=int(t.get("total_steps") or len(steps)),
    )


def _load_task_index(tasks_path: Path) -> dict:
    if tasks_path.is_file():
        return {t.task_id: t for t in load_tasks(tasks_path)}
    idx = {}
    for split in ("dev", "test"):
        p = tasks_path / split / "tasks.jsonl"
        if p.exists():
            for t in load_tasks(p):
                idx[t.task_id] = t
    return idx


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--traces", required=True)
    parser.add_argument("--tasks", default="data/test/tasks.jsonl")
    parser.add_argument("--out", default="docs/analysis/failure_taxonomy.md")
    args = parser.parse_args()

    tasks = _load_task_index(Path(args.tasks))
    traces = load_traces(Path(args.traces))
    buckets: Counter[str] = Counter()
    by_cap: dict[str, list[str]] = defaultdict(list)

    for row in traces:
        trace = _trace_from_row(row)
        task = tasks.get(trace.task_id)
        if not task:
            continue
        scores = grade_task(task, trace)
        artifact = trace.artifact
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
        by_cap[task.capability_tag.value].append(
            f"{trace.task_id}:{','.join(tags)} overall={scores.overall:.2f}"
        )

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

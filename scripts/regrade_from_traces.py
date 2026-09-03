#!/usr/bin/env python3
"""从 traces.jsonl 用当前 rule grader 重打分（无需 API）。

用于修复 grader 后刷新历史结果，避免对外数字仍来自漏洞版评分。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rhb.graders.rule import grade_task, parse_artifact
from rhb.tasks.loader import load_tasks
from rhb.tasks.schema import (
    EvalResult,
    HarnessConfig,
    TaskArtifact,
    TaskTrace,
    TraceStep,
)


def _load_task_index(data_dirs: list[Path]) -> dict:
    idx = {}
    for d in data_dirs:
        for split in ("dev", "test"):
            p = d / split / "tasks.jsonl"
            if p.exists():
                for t in load_tasks(p):
                    idx[t.task_id] = t
    return idx


def _trace_from_row(row: dict) -> TaskTrace:
    t = row.get("trace", row)
    cfg = HarnessConfig(**(t.get("config") or {}))
    steps = [TraceStep(**s) for s in (t.get("steps") or [])]
    art_raw = t.get("artifact") or {}
    if art_raw.get("raw_response"):
        artifact = (
            TaskArtifact(**art_raw)
            if "structured" in art_raw
            else parse_artifact(art_raw["raw_response"])
        )
        if not isinstance(artifact, TaskArtifact):
            artifact = parse_artifact(str(art_raw.get("raw_response", "")))
    else:
        # fall back to last step output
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--traces", required=True, help="path to traces.jsonl")
    parser.add_argument("--out-dir", required=True, help="output dir for results.json")
    parser.add_argument("--data-dir", default="data")
    args = parser.parse_args()

    tasks = _load_task_index([Path(args.data_dir), Path("data/v2"), Path("data/enhanced")])
    results: list[EvalResult] = []
    missing = []
    for line in Path(args.traces).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        trace = _trace_from_row(row)
        task = tasks.get(trace.task_id)
        if not task:
            missing.append(trace.task_id)
            continue
        scores = grade_task(task, trace)
        results.append(
            EvalResult(
                task_id=trace.task_id,
                model=trace.model,
                harness=trace.harness,
                scores=scores,
                passed=scores.overall >= 0.6,
            )
        )

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(
        json.dumps([r.model_dump(mode="json") for r in results], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    # also copy claim snapshot
    claim = Path("results/claims") / f"regrade_{out.name}.json"
    claim.parent.mkdir(parents=True, exist_ok=True)
    avg = sum(r.scores.overall for r in results) / max(len(results), 1)
    n_pass = sum(1 for r in results if r.passed)
    summary = {
        "out_dir": str(out),
        "n": len(results),
        "n_pass": n_pass,
        "mean_overall": round(avg, 4),
        "missing_tasks": missing,
        "pass_rate": round(n_pass / max(len(results), 1), 4),
    }
    claim.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""填充 human_eval pack 中可自动填入的 model_output（从 traces / mock harness）。

人工 labels 保持 null；写出标注说明。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rhb.graders.rule import parse_artifact
from rhb.harness.reference import ReferenceHarness
from rhb.tasks.loader import load_tasks
from rhb.tasks.schema import HarnessConfig, ResearchTask


def _index_traces(results_roots: list[Path]) -> dict[str, str]:
    """task_id -> best model output from traces.jsonl (prefer latest file)."""
    out: dict[str, str] = {}
    paths: list[Path] = []
    for root in results_roots:
        if root.exists():
            paths.extend(sorted(root.rglob("traces.jsonl")))
    for p in paths:
        if "smoke" in p.parts:
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            trace = row.get("trace", row)
            tid = trace.get("task_id")
            if not tid:
                continue
            art = (trace.get("artifact") or {}).get("raw_response")
            if art:
                out[tid] = art
                continue
            steps = trace.get("steps") or []
            for s in reversed(steps):
                if s.get("phase") in ("act", "recover") and s.get("output"):
                    out[tid] = s["output"]
                    break
    return out


def _task_map(data_dirs: list[Path]) -> dict[str, ResearchTask]:
    m: dict[str, ResearchTask] = {}
    for d in data_dirs:
        for split in ("dev", "test"):
            p = d / split / "tasks.jsonl"
            if p.exists():
                for t in load_tasks(p):
                    m[t.task_id] = t
    return m


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", default="data/human_eval/pack_60.jsonl")
    parser.add_argument("--out", default="data/human_eval/pack_60_filled.jsonl")
    parser.add_argument(
        "--results-root", default="results/runs", help="primary traces dir (also scans results/)"
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="overwrite existing model_output when a trace is available",
    )
    parser.add_argument(
        "--use-mock-fallback",
        action="store_true",
        default=True,
        help="无真实 trace 时用 mock reference harness 生成可标注输出",
    )
    args = parser.parse_args()

    pack_path = Path(args.pack)
    lines = pack_path.read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines if line.strip()]
    roots = [Path(args.results_root), Path("results")]
    traces = _index_traces(roots)
    tasks = _task_map([Path("data"), Path("data/v2"), Path("data/enhanced")])
    harness = ReferenceHarness(config=HarnessConfig(), mock=True)

    filled = 0
    from_trace = 0
    from_mock = 0
    missing = 0
    out_rows = []
    for row in rows:
        tid = row["task_id"]
        if row.get("model_output") and not args.refresh:
            out_rows.append(row)
            filled += 1
            if row.get("output_source") == "trace":
                from_trace += 1
            elif row.get("output_source") == "mock_reference":
                from_mock += 1
            continue
        if tid in traces:
            row = {**row, "model_output": traces[tid], "output_source": "trace"}
            from_trace += 1
            filled += 1
        elif args.use_mock_fallback and tid in tasks:
            trace = harness.run_task(tasks[tid], model="mock-for-human-eval")
            raw = trace.artifact.raw_response
            # 确保可 parse
            parse_artifact(raw)
            row = {**row, "model_output": raw, "output_source": "mock_reference"}
            from_mock += 1
            filled += 1
        else:
            row = {**row, "model_output": "", "output_source": "missing"}
            missing += 1
        # labels 一律保留人工空值
        labels = row.get("labels") or {}
        row["labels"] = {
            "task_success": labels.get("task_success"),
            "evidence_grounding": labels.get("evidence_grounding"),
            "branch_utility": labels.get("branch_utility"),
            "notes": labels.get("notes") or "",
        }
        out_rows.append(row)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for r in out_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(
        json.dumps(
            {
                "out": str(out),
                "filled": filled,
                "from_trace": from_trace,
                "from_mock": from_mock,
                "missing": missing,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

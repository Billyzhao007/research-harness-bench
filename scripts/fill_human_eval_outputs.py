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


def _index_traces(results_root: Path) -> dict[str, str]:
    """task_id -> last act/raw output from traces.jsonl."""
    out: dict[str, str] = {}
    for p in results_root.rglob("traces.jsonl"):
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
    parser.add_argument("--results-root", default="results")
    parser.add_argument(
        "--use-mock-fallback",
        action="store_true",
        default=True,
        help="无真实 trace 时用 mock reference harness 生成可标注输出",
    )
    args = parser.parse_args()

    pack_path = Path(args.pack)
    rows = [json.loads(l) for l in pack_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    traces = _index_traces(Path(args.results_root))
    tasks = _task_map([Path("data"), Path("data/v2"), Path("data/enhanced")])
    harness = ReferenceHarness(config=HarnessConfig(), mock=True)

    filled = 0
    from_trace = 0
    from_mock = 0
    missing = 0
    out_rows = []
    for row in rows:
        tid = row["task_id"]
        if row.get("model_output"):
            out_rows.append(row)
            filled += 1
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

    guide = Path("docs/human_eval/ANNOTATION_STEPS.md")
    guide.write_text(
        "\n".join(
            [
                "# 人类标注步骤（待用户完成）",
                "",
                "## 已自动完成",
                "",
                f"- 输出包：`{out}`（{filled}/{len(rows)} 条已填 `model_output`）",
                f"- 来自真实 traces：{from_trace}",
                f"- 来自 mock harness 占位：{from_mock}",
                f"- 仍缺失输出：{missing}",
                "",
                "## 需人工完成",
                "",
                "1. 复制 `data/human_eval/pack_60_filled.jsonl` → `data/human_eval/labels.jsonl`（或就地编辑）。",
                "2. **盲评**：不要打开 `oracle`、不要看 `results/*/results.json` 的 rule 分数。",
                "3. 对每条将 `labels.task_success` / `evidence_grounding` / `branch_utility`",
                "   填为离散档 `{0.0, 0.25, 0.5, 0.75, 1.0}`；`notes` 可写简短理由。",
                "4. 建议 ≥2 名标注员；先 10 题校准；|Δ|>0.25 仲裁（见 `protocol.md`）。",
                "5. 标注完成后运行：",
                "",
                "```bash",
                "uv run python scripts/calibrate_grader.py \\",
                "  --human data/human_eval/labels.jsonl \\",
                "  --auto-dir results \\",
                "  --out docs/human_eval/calibration_report.md",
                "uv run python scripts/bootstrap_item_stats.py \\",
                "  --results results/test/GLM-5.2/results.json \\",
                "  --out results/claims/item_difficulty_bootstrap.json",
                "```",
                "",
                "## 为何不用 IRT",
                "",
                "每题目前通常只有 1 次模型观测；IRT 需要每题大量不同被试响应。",
                "降级为 **bootstrap CI + 经验通过率**，并在论文 limitations 中说明。",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "out": str(out),
                "filled": filled,
                "from_trace": from_trace,
                "from_mock": from_mock,
                "missing": missing,
                "guide": str(guide),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Prepare human-eval artifacts from matrix traces (zero API)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ANNOTATOR_FIELDS = (
    "sample_id",
    "task_id",
    "capability_tag",
    "difficulty",
    "question",
    "background",
    "abstracts",
    "model_output",
    "labels",
)


def _annotator_row(row: dict) -> dict:
    out = {k: row[k] for k in ANNOTATOR_FIELDS if k in row}
    labels = out.get("labels") or {}
    out["labels"] = {
        "task_success": labels.get("task_success"),
        "evidence_grounding": labels.get("evidence_grounding"),
        "branch_utility": labels.get("branch_utility"),
        "notes": labels.get("notes") or "",
    }
    return out


def _write_annotation_sheet(rows: list[dict], out: Path) -> None:
    lines = [
        "# RHB 人类标注工作表",
        "",
        "> 盲评：勿查看 oracle 或 rule grader 分数。",
        "> 评分尺度：`0.0, 0.25, 0.5, 0.75, 1.0`（离散）。",
        "",
    ]
    for row in rows:
        lines += [
            f"## {row['sample_id']} — {row['task_id']} "
            f"({row['capability_tag']}, {row['difficulty']})",
            "",
            "### Question",
            "",
            row.get("question") or "",
            "",
            "### Background",
            "",
            row.get("background") or "",
            "",
        ]
        abstracts = row.get("abstracts") or []
        if abstracts:
            lines += ["### Abstracts", ""]
            for ab in abstracts:
                lines.append(f"- {ab}")
            lines.append("")
        output = (row.get("model_output") or "").strip()
        if len(output) > 4000:
            output = output[:4000] + "\n\n… [truncated; see JSON for full output]"
        lines += [
            "### Model output",
            "",
            "```json",
            output,
            "```",
            "",
            "### Labels (fill in JSON)",
            "",
            "- task_success: ",
            "- evidence_grounding: ",
            "- branch_utility: ",
            "- notes: ",
            "",
            "---",
            "",
        ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", default="data/human_eval/pack_60.jsonl")
    parser.add_argument("--filled", default="data/human_eval/pack_60_filled.jsonl")
    parser.add_argument("--labels-template", default="data/human_eval/labels_template.jsonl")
    parser.add_argument("--sheet", default="docs/human_eval/annotation_sheet.md")
    parser.add_argument("--results-root", default="results/runs")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    cmd = [
        sys.executable,
        str(root / "scripts/fill_human_eval_outputs.py"),
        "--pack",
        args.pack,
        "--out",
        args.filled,
        "--results-root",
        args.results_root,
        "--refresh",
    ]
    subprocess.check_call(cmd, cwd=root)

    rows = [
        json.loads(line)
        for line in Path(args.filled).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    annotator_rows = [_annotator_row(r) for r in rows]

    labels_template = Path(args.labels_template)
    labels_template.parent.mkdir(parents=True, exist_ok=True)
    with labels_template.open("w", encoding="utf-8") as f:
        for row in annotator_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    _write_annotation_sheet(annotator_rows, Path(args.sheet))

    missing = sum(1 for r in rows if not (r.get("model_output") or "").strip())
    from_trace = sum(1 for r in rows if r.get("output_source") == "trace")
    print(
        json.dumps(
            {
                "filled": args.filled,
                "labels_template": str(labels_template),
                "annotation_sheet": args.sheet,
                "n_samples": len(rows),
                "from_trace": from_trace,
                "missing_output": missing,
                "next_step": "Copy labels_template.jsonl → labels.jsonl and fill labels",
            },
            indent=2,
        )
    )
    if missing:
        raise SystemExit(f"ERROR: {missing} samples still missing model_output")


if __name__ == "__main__":
    main()

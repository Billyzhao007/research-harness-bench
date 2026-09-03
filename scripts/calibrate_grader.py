#!/usr/bin/env python3
"""Calibrate rule grader vs human labels (offline stats)."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def _spearman(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return float("nan")

    def rank(vals: list[float]) -> list[float]:
        order = sorted(range(n), key=lambda i: vals[i])
        ranks = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                ranks[order[k]] = avg
            i = j + 1
        return ranks

    rx, ry = rank(xs), rank(ys)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=False))
    denx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    deny = math.sqrt(sum((b - my) ** 2 for b in ry))
    if denx == 0 or deny == 0:
        return float("nan")
    return num / (denx * deny)


def _run_priority(path: Path) -> int:
    name = path.parent.name
    if name.endswith("_test_ref_struct"):
        return 4
    if name.endswith("_dev_ref_struct"):
        return 3
    if "_test_" in name:
        return 2
    if "mock" in name.lower():
        return 0
    return 1


def _load_auto_scores(results_roots: list[Path]) -> dict[str, dict]:
    """task_id -> scores; prefer matrix ref_struct runs over legacy paths."""
    ranked: dict[str, tuple[int, dict]] = {}
    seen_paths: list[Path] = []
    for root in results_roots:
        if not root.exists():
            continue
        seen_paths.extend(sorted(root.rglob("results.json")))
    for p in seen_paths:
        if "smoke" in p.parts:
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        prio = _run_priority(p)
        for r in data:
            tid = r.get("task_id")
            scores = r.get("scores", {})
            if not tid or not scores:
                continue
            prev = ranked.get(tid)
            if prev is None or prio >= prev[0]:
                ranked[tid] = (prio, scores)
    return {tid: scores for tid, (_, scores) in ranked.items()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--human", default="data/human_eval/labels.jsonl")
    parser.add_argument("--results-root", default="results/runs")
    parser.add_argument("--auto-dir", default="results", help="legacy fallback scan root")
    parser.add_argument("--out", default="docs/human_eval/calibration_report.md")
    args = parser.parse_args()

    human_path = Path(args.human)
    rows = []
    if human_path.exists():
        for line in human_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))

    auto = _load_auto_scores([Path(args.results_root), Path(args.auto_dir)])

    paired = []
    for row in rows:
        tid = row.get("task_id")
        labels = row.get("labels") or {}
        if tid in auto and labels.get("task_success") is not None:
            paired.append((labels, auto[tid]))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    labeled = sum(1 for row in rows if (row.get("labels") or {}).get("task_success") is not None)

    lines = [
        "# Grader 校准报告",
        "",
        f"- 人类标注条数：{len(rows)}",
        f"- 已填 task_success 标签：{labeled}",
        f"- 可配对条数（有标签且有 auto 分）：{len(paired)}",
        f"- auto 分数索引：{len(auto)} tasks from `{args.results_root}` "
        f"(+ legacy `{args.auto_dir}`)",
        "",
    ]
    if not paired:
        lines += [
            "## 状态",
            "",
            "尚无完整人类标签。请按 [ANNOTATION_STEPS.md](ANNOTATION_STEPS.md) "
            "完成标注后重跑本脚本。",
            "",
            "1. `python scripts/prepare_human_eval.py` 生成 `labels_template.jsonl`",
            "2. 复制为 `data/human_eval/labels.jsonl` 并填写 labels",
            "3. 重跑本脚本",
            "",
            "占位结论：rule grader 已完成对抗硬化（evidence 不读 raw、HF diversity、schema）；",
            "正式 ρ / κ 待 60 样本标注后填入。",
            "",
        ]
    else:
        metrics = ["task_success", "evidence_grounding", "branch_utility"]
        lines.append("## Spearman ρ")
        lines.append("")
        for m in metrics:
            xs = [float(p[0][m]) for p in paired if p[0].get(m) is not None]
            ys = [float(p[1].get(m, 0.0)) for p in paired if p[0].get(m) is not None]
            rho = _spearman(xs, ys) if len(xs) >= 2 else float("nan")
            lines.append(f"- `{m}`: ρ = {rho:.3f} (n={len(xs)})")
        lines.append("")

    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()

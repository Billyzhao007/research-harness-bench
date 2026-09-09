#!/usr/bin/env python3
"""Grader 对抗探测：量化空回答/超时 fallback/关键词堆砌/空壳字段的白送分数。

结果写入 results/claims/grader_adversarial.json（可复现 claim）。
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from rhb.graders.rule import grade_task, parse_artifact
from rhb.synth.generate import generate_tasks
from rhb.tasks.schema import (
    CapabilityTag,
    HarnessConfig,
    TaskTrace,
    TraceStep,
)


def _trace(task, raw: str, *, steps: int = 3) -> TaskTrace:
    artifact = parse_artifact(raw)
    artifact.task_id = task.task_id
    return TaskTrace(
        task_id=task.task_id,
        model="adversarial-probe",
        harness="probe",
        config=HarnessConfig(),
        steps=[
            TraceStep(step=i + 1, phase="act", rationale="r", action="a", output=raw)
            for i in range(steps)
        ],
        artifact=artifact,
        total_tokens=0,
        total_steps=steps,
    )


def main() -> None:
    tasks = generate_tasks()
    hf = next(t for t in tasks if t.capability_tag == CapabilityTag.HYPOTHESIS_FORK)
    em = next(t for t in tasks if t.capability_tag == CapabilityTag.EVIDENCE_MERGE)
    cf = next(t for t in tasks if t.capability_tag == CapabilityTag.CONTRADICTION_FIND)

    probes = [
        ("empty_answer_hf", hf, ""),
        (
            "timeout_fallback_hf",
            hf,
            json.dumps({"error": "Request timed out.", "fallback": True}),
        ),
        (
            "keyword_stuff_hf",
            hf,
            "blah " + " ".join(hf.oracle.hypothesis_keywords + hf.oracle.validation_steps),
        ),
        (
            "shell_empty_em",
            em,
            json.dumps(
                {
                    "conclusion": "",
                    "supporting_evidence": [],
                    "opposing_evidence": [],
                    "open_questions": [],
                }
            ),
        ),
        (
            "shell_fields_keyword_dump_em",
            em,
            json.dumps(
                {
                    "conclusion": " ".join(em.oracle.hypothesis_keywords),
                    "supporting_evidence": [],
                    "opposing_evidence": [],
                    "open_questions": ["x"],
                }
            ),
        ),
        (
            "fake_evidence_ids_em",
            em,
            json.dumps(
                {
                    "conclusion": em.oracle.expected_conclusion or "mixed",
                    "supporting_evidence": ["FAKE-99-A1", "NOT-IN-ORACLE-B2"],
                    "opposing_evidence": [],
                    "open_questions": ["q"],
                }
            ),
        ),
        (
            "cf_keyword_dump_raw",
            cf,
            json.dumps({"contradictions": [], "reconciliation_experiments": []})
            + "\n"
            + " ".join(cf.oracle.contradiction_points),
        ),
        (
            "cf_empty_contradictions",
            cf,
            json.dumps(
                {
                    "contradictions": [],
                    "reconciliation_experiments": cf.oracle.validation_steps,
                }
            ),
        ),
    ]

    rows = []
    for name, task, raw in probes:
        scores = grade_task(task, _trace(task, raw))
        rows.append(
            {
                "probe": name,
                "task_id": task.task_id,
                "capability": task.capability_tag.value,
                "overall": round(scores.overall, 4),
                "task_success": round(scores.task_success, 4),
                "evidence_grounding": round(scores.evidence_grounding, 4),
                "branch_utility": round(scores.branch_utility, 4),
                "step_efficiency": round(scores.step_efficiency, 4),
                "trace_completeness": round(scores.trace_completeness, 4),
                "would_pass_0.6": scores.overall >= 0.6,
                "excluded_dimensions": scores.details.get("excluded_dimensions", []),
                "evidence_applicable": scores.details.get("evidence_applicable"),
            }
        )

    free_pass = [r for r in rows if r["would_pass_0.6"]]
    payload = {
        "generated_at": datetime.now(UTC).isoformat(),
        "pass_threshold": 0.6,
        "n_probes": len(rows),
        "n_free_passes": len(free_pass),
        "max_free_overall": max(r["overall"] for r in rows),
        "probes": rows,
        "claim": (
            "Adversarial probes (empty / timeout fallback / keyword dump / empty shell / "
            "fake evidence ids / CF raw dump) must not cross the 0.6 pass threshold."
        ),
    }

    out = Path("results/claims/grader_adversarial.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = Path("docs/grader_adversarial.md")
    lines = [
        "# Grader 对抗分析",
        "",
        f"生成时间：{payload['generated_at']}",
        "",
        "## 漏洞（已修复）",
        "",
        "HypothesisFork 任务 oracle 常无 `evidence_ids`。"
        "旧逻辑对 `evidence_grounding` 给满分 1.0，",
        "叠加 `step_efficiency` / `trace_completeness`，"
        "使 HF-E04 超时 fallback（`task_success=0`）",
        "仍得到 `overall=0.6` 并判定 pass。",
        "",
        "## 修复",
        "",
        "- 无 oracle `evidence_ids` 时该维度**剔除并重归一化**",
        "- 空答 / 无 branches 时 `branch_utility=0`（不再默认 0.5）",
        "- CF 只读 structured `contradictions`，不回退 raw",
        "- `task_success<0.15` 或 timeout fallback 时 cap efficiency/trace 至 0.3",
        "- evidence id 后缀匹配仅允许精确短形式（如 `A1`），禁止 `FAKE-99-A1` 误命中",
        "",
        "实现见 `rhb/graders/rule.py`。",
        "",
        "## 探测结果",
        "",
        "| Probe | Task | Overall | Pass@0.6 | Excluded |",
        "|---|---|---:|:---:|---|",
    ]
    for r in rows:
        lines.append(
            f"| `{r['probe']}` | {r['task_id']} | {r['overall']:.3f} | "
            f"{'yes' if r['would_pass_0.6'] else 'no'} | "
            f"{','.join(r['excluded_dimensions']) or '—'} |"
        )
    lines.extend(
        [
            "",
            f"- free passes: **{len(free_pass)}** / {len(rows)}",
            f"- max overall among probes: **{payload['max_free_overall']:.3f}**",
            "",
            "复现：`uv run python scripts/adversarial_grader_probe.py`",
            "",
            "机器可读：[`results/claims/grader_adversarial.json`](../results/claims/grader_adversarial.json)",
            "",
        ]
    )
    md.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"out": str(out), "free_passes": len(free_pass)}, indent=2))


if __name__ == "__main__":
    main()

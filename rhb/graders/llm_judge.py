from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI

from rhb.graders.rule import grade_task
from rhb.tasks.schema import MetricScores, ResearchTask, TaskTrace

JUDGE_PROMPT = """You are an expert research-methodology evaluator.
Given a benchmark task and model output, score quality from 0.0 to 1.0.

Return strict JSON:
{
  "task_success": 0.0,
  "evidence_grounding": 0.0,
  "branch_utility": 0.0,
  "step_efficiency": 0.0,
  "trace_completeness": 0.0,
  "rationale": "short explanation"
}

Task:
{task}

Model output:
{output}
"""


def llm_judge_grade(
    task: ResearchTask,
    trace: TaskTrace,
    *,
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
) -> MetricScores:
    """Optional semantic grader using an OpenAI-compatible endpoint."""

    api_key = api_key or os.getenv("OPENAI_API_KEY", "dummy")
    base_url = base_url or os.getenv("OPENAI_BASE_URL")
    model = model or os.getenv("RHB_JUDGE_MODEL", "gpt-4o-mini")

    client_kwargs: dict[str, Any] = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url
    client = OpenAI(**client_kwargs)

    prompt = JUDGE_PROMPT.format(
        task=task.model_dump_json(indent=2),
        output=trace.artifact.raw_response,
    )

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            response_format={"type": "json_object"},
        )
        content = resp.choices[0].message.content or "{}"
        data = json.loads(content)
        rule_scores = grade_task(task, trace)

        # Blend rule-based and judge scores for robustness.
        def blend(a, b):
            return 0.6 * a + 0.4 * b

        return MetricScores(
            task_success=blend(rule_scores.task_success, float(data.get("task_success", 0))),
            evidence_grounding=blend(
                rule_scores.evidence_grounding, float(data.get("evidence_grounding", 0))
            ),
            branch_utility=blend(rule_scores.branch_utility, float(data.get("branch_utility", 0))),
            step_efficiency=blend(
                rule_scores.step_efficiency, float(data.get("step_efficiency", 0))
            ),
            trace_completeness=blend(
                rule_scores.trace_completeness, float(data.get("trace_completeness", 0))
            ),
            overall=rule_scores.overall,
            details={"judge": data, "rule": rule_scores.details},
        )
    except Exception as exc:  # noqa: BLE001 - fallback to deterministic grader
        scores = grade_task(task, trace)
        scores.details["judge_error"] = str(exc)
        return scores

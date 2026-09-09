"""Adversarial tests for hardened rule grader — anti-gaming / leakage."""

from __future__ import annotations

import json

from rhb.graders.rule import grade_task, parse_artifact
from rhb.synth.generate import generate_tasks
from rhb.tasks.schema import (
    CapabilityTag,
    HarnessConfig,
    TaskTrace,
    TraceStep,
)


def _trace_from_raw(task, raw: str, *, steps: int = 3) -> TaskTrace:
    artifact = parse_artifact(raw)
    artifact.task_id = task.task_id
    return TaskTrace(
        task_id=task.task_id,
        model="adv",
        harness="adv",
        config=HarnessConfig(),
        steps=[
            TraceStep(step=i + 1, phase="act", rationale="r", action="a", output=raw)
            for i in range(steps)
        ],
        artifact=artifact,
        total_tokens=10,
        total_steps=steps,
    )


def _em_task():
    return next(t for t in generate_tasks() if t.capability_tag == CapabilityTag.EVIDENCE_MERGE)


def _hf_task():
    return next(t for t in generate_tasks() if t.capability_tag == CapabilityTag.HYPOTHESIS_FORK)


def _cf_task():
    return next(t for t in generate_tasks() if t.capability_tag == CapabilityTag.CONTRADICTION_FIND)


def test_evidence_grounding_no_raw_leakage():
    """Oracle ids only in raw prose (not structured citations) must not score full grounding."""
    task = _em_task()
    oracle_ids = task.oracle.evidence_ids
    # Malicious: put all evidence ids in free text but empty citation fields
    raw = json.dumps(
        {
            "conclusion": "Unrelated fluff without method tokens.",
            "supporting_evidence": [],
            "opposing_evidence": [],
            "open_questions": ["q"],
            "note": "I saw " + " ".join(oracle_ids),
        }
    )
    # Also append ids outside JSON to try raw leakage
    raw = raw + "\n" + " ".join(oracle_ids)
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.evidence_grounding == 0.0


def test_evidence_grounding_structured_citation_counts():
    task = _em_task()
    ids = task.oracle.evidence_ids
    raw = json.dumps(
        {
            "conclusion": task.oracle.expected_conclusion or "mixed evidence",
            "supporting_evidence": ids[: max(1, len(ids) // 2)],
            "opposing_evidence": ids[len(ids) // 2 :],
            "open_questions": ["Need larger sample"],
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.evidence_grounding >= 0.99


def test_keyword_dump_in_raw_does_not_inflate_hf():
    """Keyword stuffing only in non-structured raw should not max task_success."""
    task = _hf_task()
    kws = " ".join(task.oracle.hypothesis_keywords + task.oracle.validation_steps)
    raw = "blah " + kws  # no JSON
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.task_success < 0.35
    assert scores.details["field_score"] < 0.2


def test_duplicate_hypotheses_low_branch_utility():
    task = _hf_task()
    raw = json.dumps(
        {
            "hypotheses": [
                "Same claim about architecture effects on accuracy",
                "Same claim about architecture effects on accuracy",
                "Same claim about architecture effects on accuracy",
            ],
            "validation_steps": task.oracle.validation_steps,
            "rationale": "dup",
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.branch_utility < 0.35


def test_diverse_hypotheses_higher_branch_utility():
    task = _hf_task()
    raw = json.dumps(
        {
            "hypotheses": [
                "Architecture inductive bias drives the gain on in-distribution data",
                "Optimization schedule alone explains improvements under matched compute",
                "Reported gains vanish under distribution shift and protocol unification",
            ],
            "validation_steps": task.oracle.validation_steps,
            "rationale": "three mechanisms",
            "branches": [
                {"id": "b1", "content": "architecture-centric explanation"},
                {"id": "b2", "content": "optimizer-centric explanation"},
                {"id": "b3", "content": "data-shift explanation"},
            ],
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.branch_utility >= 0.5


def test_empty_json_schema_penalty():
    task = _em_task()
    raw = json.dumps({})
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.details["schema_score"] == 0.0
    assert scores.task_success < 0.3


def test_parse_artifact_dict_citations():
    raw = json.dumps(
        {
            "conclusion": "c",
            "supporting_evidence": [{"id": "EM-E01-A1", "claim": "x"}],
            "opposing_evidence": [],
            "open_questions": ["q"],
        }
    )
    art = parse_artifact(raw)
    assert "EM-E01-A1" in art.cited_evidence_ids


def test_no_oracle_evidence_excluded_from_overall():
    """无 oracle evidence_ids 时不得给 evidence_grounding=1.0 白送 overall（HF-E04 漏洞）。"""
    task = _hf_task()
    assert not task.oracle.evidence_ids
    # 超时 fallback：task_success≈0，但 steps 齐全 → efficiency/trace 满分
    raw = json.dumps({"error": "Request timed out.", "fallback": True})
    scores = grade_task(task, _trace_from_raw(task, raw, steps=3))
    assert scores.details.get("evidence_applicable") is False
    assert "evidence_grounding" in scores.details.get("excluded_dimensions", [])
    assert scores.task_success < 0.2
    # 修复后不应仅靠效率/完整性过 0.6 阈值
    assert scores.overall < 0.6


def test_empty_answer_low_overall():
    task = _hf_task()
    scores = grade_task(task, _trace_from_raw(task, "", steps=1))
    assert scores.overall < 0.5
    assert scores.overall < 0.6
    assert scores.task_success < 0.15
    assert scores.branch_utility == 0.0
    assert scores.step_efficiency <= 0.3
    assert scores.trace_completeness <= 0.3


def test_shell_fields_empty_content_penalized():
    """字段齐全但内容为空：不应高 task_success。"""
    task = _em_task()
    raw = json.dumps(
        {
            "conclusion": "",
            "supporting_evidence": [],
            "opposing_evidence": [],
            "open_questions": [],
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.task_success < 0.35
    assert scores.evidence_grounding < 0.2


def test_keyword_stuffing_structured_not_enough_alone():
    """仅堆砌关键词、缺假设多样性时 branch/task 受限。"""
    task = _hf_task()
    kws = task.oracle.hypothesis_keywords + task.oracle.validation_steps
    raw = json.dumps(
        {
            "hypotheses": [" ".join(kws)],
            "validation_steps": kws,
            "rationale": " ".join(kws),
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.branch_utility < 0.35


def test_fake_evidence_ids_do_not_inflate_grounding():
    task = _em_task()
    raw = json.dumps(
        {
            "conclusion": task.oracle.expected_conclusion or "mixed",
            "supporting_evidence": ["FAKE-99-A1", "NOT-IN-ORACLE-B2"],
            "opposing_evidence": [],
            "open_questions": ["q"],
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.evidence_grounding == 0.0


def test_cf_keyword_dump_in_raw_does_not_score():
    """Contradiction keywords only in raw prose must not inflate CF task_success."""
    task = _cf_task()
    kws = " ".join(task.oracle.contradiction_points)
    raw = json.dumps({"contradictions": [], "reconciliation_experiments": []}) + "\n" + kws
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.task_success < 0.35
    assert scores.overall < 0.6


def test_cf_keyword_stuff_structured_still_below_pass():
    """Structured keyword blob can inflate task_success but must not pass overall."""
    task = _cf_task()
    kws = task.oracle.contradiction_points
    raw = json.dumps(
        {
            "contradictions": [" ".join(kws)],
            "reconciliation_experiments": kws,
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.overall < 0.6


def test_cf_empty_contradictions_penalized():
    task = _cf_task()
    raw = json.dumps(
        {
            "contradictions": [],
            "reconciliation_experiments": task.oracle.validation_steps,
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.task_success < 0.45
    assert scores.overall < 0.6


def test_timeout_fallback_caps_efficiency():
    task = _hf_task()
    raw = json.dumps({"error": "Request timed out.", "fallback": True})
    scores = grade_task(task, _trace_from_raw(task, raw, steps=3))
    assert scores.step_efficiency <= 0.3
    assert scores.trace_completeness <= 0.3
    assert scores.overall < 0.6


def test_em_with_oracle_ids_keeps_evidence_dimension():
    task = _em_task()
    assert task.oracle.evidence_ids
    raw = json.dumps(
        {
            "conclusion": task.oracle.expected_conclusion or "mixed",
            "supporting_evidence": task.oracle.evidence_ids,
            "opposing_evidence": [],
            "open_questions": ["q"],
        }
    )
    scores = grade_task(task, _trace_from_raw(task, raw))
    assert scores.details.get("evidence_applicable") is True
    assert "evidence_grounding" not in scores.details.get("excluded_dimensions", [])
    assert scores.evidence_grounding >= 0.99

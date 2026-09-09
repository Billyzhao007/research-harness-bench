from __future__ import annotations

import json
import re
from typing import Any

from rhb.tasks.schema import MetricScores, ResearchTask, RubricWeights, TaskArtifact, TaskTrace


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _token_set(text: str, *, min_len: int = 4) -> set[str]:
    return {t for t in re.split(r"[^a-z0-9]+", _normalize(text)) if len(t) >= min_len}


def _extract_json_blob(text: str) -> dict[str, Any]:
    text = text.strip()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group())
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass
    return {}


def _field_presence_score(structured: dict[str, Any], required_fields: list[str]) -> float:
    if not required_fields:
        return 1.0
    hits = sum(1 for field in required_fields if field in structured and structured[field])
    return hits / len(required_fields)


def _keyword_hit_score(text: str, keywords: list[str]) -> float:
    """Score keyword hits; phrase keywords require full phrase, else token overlap."""
    if not keywords:
        return 1.0
    norm = _normalize(text)
    hits = 0
    for kw in keywords:
        nkw = _normalize(kw)
        if not nkw:
            continue
        if " " in nkw or len(nkw) >= 6:
            if nkw in norm:
                hits += 1
        else:
            tokens = _token_set(nkw, min_len=3)
            if tokens and all(t in norm for t in tokens):
                hits += 1
    return hits / len(keywords)


def _normalize_evidence_id(eid: str) -> str:
    """Normalize evidence ids like EM-E01-A1 / [EM-E01-A1] / em-e01-a1."""
    s = _normalize(eid)
    s = s.strip("[]()\"'")
    return s


def _cited_ids_from_artifact(artifact: TaskArtifact) -> set[str]:
    """Only count structured citation fields — never raw_response (prevents leakage)."""
    cited: set[str] = set()
    for x in artifact.cited_evidence_ids:
        cited.add(_normalize_evidence_id(str(x)))
    structured = artifact.structured
    for key in ("supporting_evidence", "opposing_evidence", "cited_evidence", "evidence_ids"):
        vals = structured.get(key, [])
        if isinstance(vals, str):
            vals = [vals]
        if isinstance(vals, list):
            for v in vals:
                if isinstance(v, dict):
                    eid = v.get("id") or v.get("evidence_id")
                    if eid:
                        cited.add(_normalize_evidence_id(str(eid)))
                else:
                    cited.add(_normalize_evidence_id(str(v)))
    return {c for c in cited if c}


def _evidence_grounding_score(artifact: TaskArtifact, oracle_ids: list[str]) -> float | None:
    """Fraction of oracle evidence ids cited in structured fields only (no raw leakage).

    Returns None when the oracle has no evidence_ids — caller must drop this dimension
    and renormalize weights (never treat \"no requirement\" as a free 1.0).
    """
    if not oracle_ids:
        return None
    cited = _cited_ids_from_artifact(artifact)
    hits = 0
    for eid in oracle_ids:
        ne = _normalize_evidence_id(eid)
        if ne in cited:
            hits += 1
            continue
        # Allow exact short suffix only (e.g. oracle EM-E01-A1 vs cited A1), not fake-99-A1
        if "-" in ne:
            short = ne.rsplit("-", 1)[-1]
            if short and short in cited:
                hits += 1
    return hits / len(oracle_ids)


def _renormalized_overall(
    components: list[tuple[str, float | None, float]],
) -> tuple[float, dict[str, Any]]:
    """Weighted sum with inactive dimensions dropped and remaining weights renormalized.

    Each component is (name, score_or_None, weight). None score or weight<=0 => excluded.
    """
    active: list[tuple[str, float, float]] = []
    excluded: list[str] = []
    for name, score, weight in components:
        if score is None or weight <= 0:
            excluded.append(name)
            continue
        active.append((name, float(score), float(weight)))
    total_w = sum(w for _, _, w in active)
    if total_w <= 0:
        return 0.0, {"active_weights": {}, "excluded_dimensions": excluded, "renormalized": True}
    active_weights = {name: w / total_w for name, _, w in active}
    overall = sum(score * active_weights[name] for name, score, _ in active)
    return overall, {
        "active_weights": active_weights,
        "excluded_dimensions": excluded,
        "renormalized": bool(excluded),
    }


def _hypothesis_diversity_score(hypotheses: list[str]) -> float:
    """Reward >=2 distinct hypotheses with low token overlap (anti-paraphrase gaming)."""
    cleaned = [h.strip() for h in hypotheses if str(h).strip()]
    if len(cleaned) < 2:
        return 0.0
    norms = [_normalize(h) for h in cleaned]
    unique = set(norms)
    uniqueness = len(unique) / len(norms)
    # pairwise Jaccard on tokens: lower overlap -> higher diversity bonus
    token_sets = [_token_set(h) for h in cleaned]
    pairs = 0
    jacc_sum = 0.0
    for i in range(len(token_sets)):
        for j in range(i + 1, len(token_sets)):
            a, b = token_sets[i], token_sets[j]
            if not a and not b:
                continue
            pairs += 1
            inter = len(a & b)
            union = len(a | b) or 1
            jacc_sum += inter / union
    avg_jacc = jacc_sum / pairs if pairs else 1.0
    diversity = 1.0 - avg_jacc
    return _clamp(0.5 * uniqueness + 0.5 * diversity)


def _branch_utility_score(artifact: TaskArtifact) -> float:
    branches = artifact.branches
    if not branches:
        return _hypothesis_diversity_score(artifact.hypotheses) if artifact.hypotheses else 0.0
    texts = []
    for b in branches:
        if isinstance(b, dict):
            texts.append(_normalize(str(b.get("content") or b.get("hypothesis") or b)))
        else:
            texts.append(_normalize(str(b)))
    texts = [t for t in texts if t]
    if len(texts) < 2:
        return 0.0
    return _hypothesis_diversity_score(texts)


def _step_efficiency_score(trace: TaskTrace, difficulty: str) -> float:
    budget = {"easy": 4, "medium": 6, "hard": 8}[difficulty]
    used = max(trace.total_steps, len(trace.steps))
    if used == 0:
        return 0.0
    return _clamp(budget / used)


def _trace_completeness_score(trace: TaskTrace) -> float:
    if not trace.steps:
        return 0.0
    with_rationale = sum(1 for s in trace.steps if s.rationale.strip())
    return with_rationale / len(trace.steps)


def _is_fallback_response(structured: dict[str, Any], raw: str) -> bool:
    if structured.get("fallback") or structured.get("error"):
        return True
    norm = _normalize(raw)
    return "timed out" in norm or "timeout" in norm


def _contradiction_score(artifact: TaskArtifact, points: list[str]) -> float:
    if not points:
        return 1.0
    # Structured contradictions only — never raw_response (anti keyword dump)
    structured_text = " ".join(str(c) for c in artifact.contradictions)
    text = _normalize(structured_text)
    if not text.strip():
        return 0.0
    hits = 0
    for p in points:
        tokens = [t for t in re.split(r"[^a-z0-9]+", _normalize(p)) if len(t) > 3]
        if tokens and sum(1 for t in tokens if t in text) >= max(1, len(tokens) // 2):
            hits += 1
    return hits / len(points)


def _schema_valid_score(structured: dict[str, Any], required_fields: list[str]) -> float:
    """JSON schema-ish: required fields present and non-empty with correct-ish types."""
    if not required_fields:
        return 1.0 if structured else 0.0
    if not structured:
        return 0.0
    hits = 0
    for field in required_fields:
        val = structured.get(field)
        if val is None or val == "" or val == [] or val == {}:
            continue
        # list-like fields should be lists
        if (
            field.endswith("s")
            and field not in ("hypothesis",)
            and not isinstance(val, (list, str))
        ):
            continue
        hits += 1
    return hits / len(required_fields)


def parse_artifact(raw_response: str) -> TaskArtifact:
    structured = _extract_json_blob(raw_response)

    hypotheses = structured.get("hypotheses", [])
    if isinstance(hypotheses, str):
        hypotheses = [hypotheses]
    if not isinstance(hypotheses, list):
        hypotheses = []

    cited = list(structured.get("supporting_evidence", []) or []) + list(
        structured.get("cited_evidence", []) or []
    )
    if isinstance(cited, str):
        cited = [cited]
    # flatten dict citations
    flat_cited: list[str] = []
    for x in cited:
        if isinstance(x, dict):
            eid = x.get("id") or x.get("evidence_id")
            if eid:
                flat_cited.append(str(eid))
        else:
            flat_cited.append(str(x))
    cited = flat_cited

    contradictions = structured.get("contradictions", [])
    if isinstance(contradictions, str):
        contradictions = [contradictions]
    if not isinstance(contradictions, list):
        contradictions = []

    validation_steps = structured.get(
        "validation_steps", structured.get("reconciliation_experiments", [])
    )
    if isinstance(validation_steps, str):
        validation_steps = [validation_steps]
    if not isinstance(validation_steps, list):
        validation_steps = []

    branches = structured.get("branches", [])
    if not isinstance(branches, list):
        branches = []

    return TaskArtifact(
        task_id="",
        raw_response=raw_response,
        structured=structured,
        cited_evidence_ids=[str(x) for x in cited],
        hypotheses=[str(x) for x in hypotheses],
        contradictions=[str(x) for x in contradictions],
        validation_steps=[str(x) for x in validation_steps],
        branches=branches,
    )


def grade_task(
    task: ResearchTask,
    trace: TaskTrace,
    weights: RubricWeights | None = None,
) -> MetricScores:
    weights = weights or task.rubric_weights
    artifact = trace.artifact
    artifact.task_id = task.task_id
    structured = artifact.structured

    field_score = _field_presence_score(structured, task.oracle.required_fields)
    schema_score = _schema_valid_score(structured, task.oracle.required_fields)
    # Blend presence + schema validity
    field_score = 0.6 * field_score + 0.4 * schema_score

    # Keywords scored on structured content + hypotheses/validation, not raw dump gaming
    structured_blob = json.dumps(structured, ensure_ascii=False) if structured else ""
    keyword_corpus = " ".join(
        [
            structured_blob,
            " ".join(artifact.hypotheses),
            " ".join(artifact.validation_steps),
            " ".join(artifact.contradictions),
        ]
    )
    keyword_score = _keyword_hit_score(
        keyword_corpus,
        task.oracle.hypothesis_keywords + task.oracle.contradiction_points,
    )
    validation_score = _keyword_hit_score(
        " ".join(artifact.validation_steps) + " " + structured_blob,
        task.oracle.validation_steps,
    )

    if task.capability_tag.value == "HypothesisFork":
        diversity = _hypothesis_diversity_score(artifact.hypotheses)
        task_success = (
            0.35 * field_score + 0.25 * keyword_score + 0.20 * validation_score + 0.20 * diversity
        )
    elif task.capability_tag.value == "EvidenceMerge":
        conclusion = str(structured.get("conclusion", ""))
        expected = task.oracle.expected_conclusion or ""
        conclusion_score = 0.5
        if expected:
            exp_tokens = [t for t in re.split(r"[^a-z0-9]+", _normalize(expected)) if len(t) > 4]
            if exp_tokens:
                conclusion_score = sum(1 for t in exp_tokens if t in _normalize(conclusion)) / len(
                    exp_tokens
                )
        task_success = 0.4 * field_score + 0.4 * conclusion_score + 0.2 * keyword_score
    else:
        contra_score = _contradiction_score(artifact, task.oracle.contradiction_points)
        task_success = 0.4 * field_score + 0.4 * contra_score + 0.2 * validation_score

    evidence_raw = _evidence_grounding_score(artifact, task.oracle.evidence_ids)
    # HypothesisFork 通常无 oracle evidence_ids：该维剔除后重归一，避免超时 fallback 白拿满分
    branch_utility = _branch_utility_score(artifact)
    step_efficiency = _step_efficiency_score(trace, task.difficulty.value)
    trace_completeness = _trace_completeness_score(trace)

    # 空壳 / fallback：低 task_success 时不让 efficiency/trace 白送满分
    if task_success < 0.15 or _is_fallback_response(structured, artifact.raw_response):
        cap = 0.3
        step_efficiency = min(step_efficiency, cap)
        trace_completeness = min(trace_completeness, cap)

    # Fallback / 超时空壳：task_success 已为 0 时仍可能因效率/完整性满分凑过阈值；
    # evidence 维剔除后 HF 超时案例 overall 会落到阈值以下（见对抗分析）。
    overall, weight_meta = _renormalized_overall(
        [
            ("task_success", task_success, weights.task_success),
            ("evidence_grounding", evidence_raw, weights.evidence_grounding),
            ("branch_utility", branch_utility, weights.branch_utility),
            ("step_efficiency", step_efficiency, weights.step_efficiency),
            ("trace_completeness", trace_completeness, weights.trace_completeness),
        ]
    )
    # 对外仍报告 0.0 占位（维已剔除），避免把 None 写进 JSON schema
    evidence_grounding = 0.0 if evidence_raw is None else evidence_raw

    return MetricScores(
        task_success=_clamp(task_success),
        evidence_grounding=_clamp(evidence_grounding),
        branch_utility=_clamp(branch_utility),
        step_efficiency=_clamp(step_efficiency),
        trace_completeness=_clamp(trace_completeness),
        overall=_clamp(overall),
        details={
            "field_score": field_score,
            "schema_score": schema_score,
            "keyword_score": keyword_score,
            "validation_score": validation_score,
            **weight_meta,
            "evidence_applicable": evidence_raw is not None,
        },
    )

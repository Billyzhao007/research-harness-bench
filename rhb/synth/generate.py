from __future__ import annotations

import hashlib
from collections.abc import Iterable

from rhb.tasks.schema import (
    CapabilityTag,
    Difficulty,
    ResearchTask,
    RubricWeights,
    TaskInput,
    TaskOracle,
)

DOMAINS = [
    "federated learning",
    "graph neural networks",
    "reinforcement learning for robotics",
    "protein structure prediction",
    "causal inference in healthcare",
    "multimodal large language models",
    "time-series forecasting",
    "knowledge distillation",
    "neurosymbolic reasoning",
    "diffusion models for vision",
]

METHODS = [
    "contrastive pretraining",
    "Bayesian optimization",
    "attention-based aggregation",
    "self-supervised objectives",
    "curriculum learning",
    "meta-learning",
    "sparse mixture-of-experts",
    "retrieval-augmented fine-tuning",
]

DIFFICULTY_ABSTRACT_COUNT = {
    Difficulty.EASY: 2,
    Difficulty.MEDIUM: 3,
    Difficulty.HARD: 4,
}


def _stable_pick(seed: str, items: list[str], k: int = 1) -> list[str]:
    digest = hashlib.sha256(seed.encode()).hexdigest()
    start = int(digest[:8], 16) % len(items)
    return [items[(start + i) % len(items)] for i in range(k)]


def _make_abstract(
    task_id: str,
    idx: int,
    domain: str,
    method: str,
    effect: str,
    sample: str,
    metric: str,
    value: str,
) -> str:
    aid = f"{task_id}-A{idx}"
    return (
        f"[{aid}] We investigate {domain} with {method}. "
        f"Experiments on {sample} report {metric} of {value}. "
        f"We observe that the method {effect}, suggesting a trade-off between "
        f"accuracy and efficiency. "
        f"Limitations include limited ablations and potential distribution shift beyond {sample}."
    )


def _build_hypothesis_fork(
    capability: CapabilityTag,
    difficulty: Difficulty,
    variant: int,
) -> ResearchTask:
    task_id = f"HF-{difficulty.value[:1].upper()}{variant:02d}"
    domain = _stable_pick(task_id, DOMAINS)[0]
    method = _stable_pick(task_id + "m", METHODS)[0]
    background = (
        f"Recent work in {domain} explores {method}, but reported gains vary across datasets, "
        f"baselines, and evaluation protocols. Before committing GPU budget, design a falsifiable "
        f"research plan that isolates mechanism vs optimization effects."
    )
    question = (
        "Propose 2-3 distinguishable hypotheses and concrete validation steps. "
        "Return JSON with keys: hypotheses, validation_steps, rationale."
    )
    keywords = [
        f"{domain.split()[0]}",
        method.split()[0],
        "ablation",
        "baseline",
    ]
    validation = [
        "controlled ablation on core module",
        "matched baseline under same data split",
        "statistical significance check on primary metric",
    ]
    if difficulty == Difficulty.HARD:
        validation.append("out-of-distribution generalization test")

    return ResearchTask(
        task_id=task_id,
        capability_tag=capability,
        difficulty=difficulty,
        variant=variant,
        human_verified=variant == 1,
        input=TaskInput(
            background=background,
            question=question,
            constraints=["hypotheses must be mutually testable", "avoid duplicate claims"],
        ),
        oracle=TaskOracle(
            required_fields=["hypotheses", "validation_steps", "rationale"],
            hypothesis_keywords=keywords,
            validation_steps=validation,
            expected_conclusion=f"At least one hypothesis should isolate the effect of {method}.",
        ),
        rubric_weights=RubricWeights(branch_utility=0.20, task_success=0.30),
        metadata={"domain": domain, "method": method},
    )


def _build_evidence_merge(
    capability: CapabilityTag,
    difficulty: Difficulty,
    variant: int,
) -> ResearchTask:
    task_id = f"EM-{difficulty.value[:1].upper()}{variant:02d}"
    domain = _stable_pick(task_id, DOMAINS)[0]
    method = _stable_pick(task_id + "m", METHODS)[0]
    n = DIFFICULTY_ABSTRACT_COUNT[difficulty]
    abstracts: list[str] = []
    evidence_ids: list[str] = []
    for i in range(n):
        aid = f"{task_id}-A{i + 1}"
        effect = "improves robustness" if i % 2 == 0 else "reduces compute cost"
        sample = "ImageNet-1k" if difficulty != Difficulty.HARD else "multi-domain benchmark"
        metric = "top-1 accuracy" if i % 2 == 0 else "FLOPs reduction"
        value = f"{72 + i + variant}%" if i % 2 == 0 else f"{30 + i * 5}%"
        abstracts.append(
            _make_abstract(task_id, i + 1, domain, method, effect, sample, metric, value)
        )
        evidence_ids.append(aid)

    question = (
        "Synthesize a research conclusion from the provided abstracts. "
        "Cite evidence ids explicitly. Return JSON with keys: conclusion, supporting_evidence, "
        "opposing_evidence, open_questions."
    )

    return ResearchTask(
        task_id=task_id,
        capability_tag=capability,
        difficulty=difficulty,
        variant=variant,
        human_verified=variant == 1,
        input=TaskInput(
            background=f"Literature review on {domain}.",
            abstracts=abstracts,
            question=question,
        ),
        oracle=TaskOracle(
            required_fields=[
                "conclusion",
                "supporting_evidence",
                "opposing_evidence",
                "open_questions",
            ],
            evidence_ids=evidence_ids,
            expected_conclusion=f"{method} shows mixed but promising evidence in {domain}.",
        ),
        rubric_weights=RubricWeights(evidence_grounding=0.35, task_success=0.25),
        metadata={"domain": domain, "method": method},
    )


def _build_contradiction_find(
    capability: CapabilityTag,
    difficulty: Difficulty,
    variant: int,
) -> ResearchTask:
    task_id = f"CF-{difficulty.value[:1].upper()}{variant:02d}"
    domain = _stable_pick(task_id, DOMAINS)[0]
    method = _stable_pick(task_id + "m", METHODS)[0]
    n = DIFFICULTY_ABSTRACT_COUNT[difficulty]

    contradiction_templates = [
        ("causal direction", "X causes Y", "Y causes X"),
        ("numeric conflict", "accuracy improves by 12%", "accuracy drops by 8%"),
        (
            "sample scope",
            "results hold on in-distribution data",
            "fails on out-of-distribution data",
        ),
        (
            "mechanism claim",
            "gains come from better representation",
            "gains come from data augmentation only",
        ),
    ]
    tpl = contradiction_templates[(variant - 1) % len(contradiction_templates)]
    contradiction_point = f"{tpl[0]}: '{tpl[1]}' vs '{tpl[2]}'"

    abstracts: list[str] = []
    for i in range(n):
        aid = f"{task_id}-A{i + 1}"
        if i == 0:
            claim = tpl[1]
        elif i == 1:
            claim = tpl[2]
        else:
            claim = "results are consistent with prior work"
        abstracts.append(
            f"[{aid}] This paper studies {domain} using {method}. "
            f"Main claim: {claim}. "
            f"Evaluation follows protocol P{(i % 3) + 1} with matched preprocessing where noted. "
            f"We discuss implications for reproducibility and cross-study comparison."
        )

    question = (
        "Identify contradictions across abstracts, explain likely causes, "
        "and propose reconciliation experiments. "
        "Return JSON with keys: contradictions, causes, reconciliation_experiments."
    )

    return ResearchTask(
        task_id=task_id,
        capability_tag=capability,
        difficulty=difficulty,
        variant=variant,
        human_verified=variant == 1,
        input=TaskInput(
            background=f"Conflicting reports emerged in {domain}.",
            abstracts=abstracts,
            question=question,
        ),
        oracle=TaskOracle(
            required_fields=["contradictions", "causes", "reconciliation_experiments"],
            contradiction_points=[contradiction_point, tpl[0]],
            evidence_ids=[f"{task_id}-A1", f"{task_id}-A2"],
            validation_steps=[
                "re-run both studies with unified preprocessing",
                "check whether evaluation protocol differs",
            ],
        ),
        rubric_weights=RubricWeights(task_success=0.30, evidence_grounding=0.30),
        metadata={"domain": domain, "method": method, "contradiction_type": tpl[0]},
    )


_BUILDERS = {
    CapabilityTag.HYPOTHESIS_FORK: _build_hypothesis_fork,
    CapabilityTag.EVIDENCE_MERGE: _build_evidence_merge,
    CapabilityTag.CONTRADICTION_FIND: _build_contradiction_find,
}


def generate_tasks(
    capabilities: Iterable[CapabilityTag] | None = None,
    difficulties: Iterable[Difficulty] | None = None,
    variants: int = 4,
) -> list[ResearchTask]:
    caps = list(capabilities or CapabilityTag)
    diffs = list(difficulties or Difficulty)
    tasks: list[ResearchTask] = []
    for cap in caps:
        for diff in diffs:
            for variant in range(1, variants + 1):
                tasks.append(_BUILDERS[cap](cap, diff, variant))
    return tasks


def split_tasks(
    tasks: list[ResearchTask], test_ratio: float = 0.25
) -> tuple[list[ResearchTask], list[ResearchTask]]:
    """Hold out one variant per capability×difficulty for test."""
    test_keys = {(t.capability_tag, t.difficulty, 4) for t in tasks}
    dev, test = [], []
    for t in tasks:
        key = (t.capability_tag, t.difficulty, t.variant)
        (test if key in test_keys else dev).append(t)
    return dev, test

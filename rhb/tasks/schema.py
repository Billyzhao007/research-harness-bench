from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class CapabilityTag(str, Enum):
    HYPOTHESIS_FORK = "HypothesisFork"
    EVIDENCE_MERGE = "EvidenceMerge"
    CONTRADICTION_FIND = "ContradictionFind"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class RubricWeights(BaseModel):
    task_success: float = 0.35
    evidence_grounding: float = 0.25
    branch_utility: float = 0.15
    step_efficiency: float = 0.10
    trace_completeness: float = 0.15


class TaskInput(BaseModel):
    background: str
    abstracts: list[str] = Field(default_factory=list)
    question: str
    constraints: list[str] = Field(default_factory=list)


class TaskOracle(BaseModel):
    required_fields: list[str] = Field(default_factory=list)
    hypothesis_keywords: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    contradiction_points: list[str] = Field(default_factory=list)
    validation_steps: list[str] = Field(default_factory=list)
    expected_conclusion: str | None = None


class ResearchTask(BaseModel):
    task_id: str
    capability_tag: CapabilityTag
    difficulty: Difficulty
    variant: int
    human_verified: bool = False
    input: TaskInput
    oracle: TaskOracle
    rubric_weights: RubricWeights = Field(default_factory=RubricWeights)
    metadata: dict[str, Any] = Field(default_factory=dict)


class HarnessConfig(BaseModel):
    """四轴 harness 配置：context / branch / evidence / recovery.

    解耦说明（相对旧实现）：
    - ``context_budget``：LLM ``max_tokens``（输出上限），不再当作 evidence JSON 的字符截断。
    - ``evidence_char_limit``：仅用于 structured ``evidence_store`` 注入 ACT 时的字符上限；
      与 context_budget 正交，factorial 中应固定其一再扫另一轴。
    - ``evidence_store``：``inline``（摘要进 prompt）vs ``structured``（先 retrieve 再注入）。
    """

    context_budget: int = 8000
    evidence_char_limit: int = 12000
    branch_policy: str = "parallel"  # parallel | sequential | none
    evidence_store: str = "inline"  # inline | structured
    recovery: str = "retry_once"  # none | retry_once | replan


class TraceStep(BaseModel):
    step: int
    phase: str
    rationale: str
    action: str
    output: str
    tokens_used: int = 0


class TaskArtifact(BaseModel):
    task_id: str
    raw_response: str
    structured: dict[str, Any] = Field(default_factory=dict)
    cited_evidence_ids: list[str] = Field(default_factory=list)
    hypotheses: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    validation_steps: list[str] = Field(default_factory=list)
    branches: list[dict[str, Any]] = Field(default_factory=list)


class TaskTrace(BaseModel):
    task_id: str
    model: str
    harness: str
    config: HarnessConfig
    steps: list[TraceStep] = Field(default_factory=list)
    artifact: TaskArtifact
    total_tokens: int = 0
    total_steps: int = 0


class MetricScores(BaseModel):
    task_success: float
    evidence_grounding: float
    branch_utility: float
    step_efficiency: float
    trace_completeness: float
    overall: float
    details: dict[str, Any] = Field(default_factory=dict)


class EvalResult(BaseModel):
    task_id: str
    model: str
    harness: str
    scores: MetricScores
    passed: bool

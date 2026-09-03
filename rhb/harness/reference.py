from __future__ import annotations

import json
import os
import re
from typing import Any

from openai import OpenAI

from rhb.config import load_dotenv
from rhb.graders.rule import parse_artifact
from rhb.harness.base import BaseHarness
from rhb.tasks.schema import HarnessConfig, ResearchTask, TaskTrace, TraceStep
from rhb.token_budget import TokenBudgetExceeded, check_budget, record_usage

load_dotenv()

SYSTEM_PROMPT = """You are a research agent harness operating in structured phases.
Rules:
1. Ground every claim in provided abstracts using their [ID] tags.
2. Return valid JSON when asked; no markdown fences.
3. Separate hypotheses/branches when exploring alternatives.
4. Flag uncertainty explicitly rather than hallucinating citations."""


def _build_user_prompt(task: ResearchTask) -> str:
    parts = [
        f"## Background\n{task.input.background}",
        f"## Question\n{task.input.question}",
    ]
    if task.input.constraints:
        parts.append("## Constraints\n" + "\n".join(f"- {c}" for c in task.input.constraints))
    if task.input.abstracts:
        parts.append("## Abstracts\n" + "\n\n".join(task.input.abstracts))
    parts.append(f"## Required JSON fields\n{', '.join(task.oracle.required_fields)}")
    return "\n\n".join(parts)


def _mock_response(task: ResearchTask) -> str:
    if task.capability_tag.value == "HypothesisFork":
        domain = task.metadata.get("domain", "the target domain")
        method = task.metadata.get("method", "the proposed method")
        return json.dumps(
            {
                "hypotheses": [
                    f"H1: {method} improves primary metric in {domain}",
                    "H2: gains are due to optimization rather than architecture",
                    "H3: effect disappears under distribution shift",
                ],
                "validation_steps": task.oracle.validation_steps,
                "rationale": "Each hypothesis isolates a distinct mechanism and can be falsified.",
                "branches": [
                    {"id": "b1", "content": "architecture-centric explanation"},
                    {"id": "b2", "content": "data-centric explanation"},
                ],
            },
            ensure_ascii=False,
        )
    if task.capability_tag.value == "EvidenceMerge":
        supporting = task.oracle.evidence_ids[: max(1, len(task.oracle.evidence_ids) // 2)]
        opposing = task.oracle.evidence_ids[len(supporting) :]
        return json.dumps(
            {
                "conclusion": task.oracle.expected_conclusion
                or "Mixed evidence with promising trend.",
                "supporting_evidence": supporting,
                "opposing_evidence": opposing,
                "open_questions": ["Need unified evaluation protocol", "Require larger sample"],
            },
            ensure_ascii=False,
        )
    return json.dumps(
        {
            "contradictions": task.oracle.contradiction_points,
            "causes": ["Different evaluation protocols", "Distinct dataset splits"],
            "reconciliation_experiments": task.oracle.validation_steps,
        },
        ensure_ascii=False,
    )


class ReferenceHarness(BaseHarness):
    name = "reference"

    def __init__(
        self,
        config: HarnessConfig | None = None,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        mock: bool = False,
    ) -> None:
        super().__init__(config)
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
        self.mock = mock or os.getenv("RHB_MOCK", "0") == "1"

    def _client(self) -> OpenAI:
        kwargs: dict[str, Any] = {"api_key": self.api_key or "dummy"}
        if self.base_url:
            kwargs["base_url"] = self.base_url
        return OpenAI(**kwargs)

    def _call_llm(
        self, model: str, user_prompt: str, *, json_mode: bool = False
    ) -> tuple[str, int]:
        if self.mock or not self.api_key:
            return _mock_response_from_prompt(user_prompt), 100

        # Pre-check budget (estimate ~8k tokens per call bidirectional)
        if os.getenv("RHB_TOKEN_ENFORCE", "1") == "1":
            try:
                check_budget(estimated=8_000)
            except TokenBudgetExceeded:
                if self.config.recovery != "none":
                    return json.dumps({"error": "token_budget_exceeded", "fallback": True}), 0
                raise

        kwargs: dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
            "timeout": 120.0,
            # context_budget = max_tokens（输出上限）；与 evidence 截断解耦
            "max_tokens": self.config.context_budget,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        try:
            resp = self._client().chat.completions.create(**kwargs)
        except Exception as exc:  # noqa: BLE001
            if self.config.recovery != "none":
                return json.dumps({"error": str(exc), "fallback": True}), 0
            raise
        content = resp.choices[0].message.content or "{}"
        usage = getattr(resp, "usage", None)
        tokens = int(getattr(usage, "total_tokens", 0) or 0)
        if os.getenv("RHB_TOKEN_ENFORCE", "1") == "1" and tokens > 0:
            record_usage(tokens, source="harness", detail=f"model={model}")
        return content, tokens

    def _step(
        self,
        steps: list[TraceStep],
        *,
        step_no: int,
        phase: str,
        rationale: str,
        action: str,
        model: str,
        prompt: str,
        json_mode: bool = False,
    ) -> tuple[str, int]:
        output, tokens = self._call_llm(model, prompt, json_mode=json_mode)
        steps.append(
            TraceStep(
                step=step_no,
                phase=phase,
                rationale=rationale,
                action=action,
                output=output,
                tokens_used=tokens,
            )
        )
        return output, tokens

    def run_task(self, task: ResearchTask, *, model: str) -> TaskTrace:
        steps: list[TraceStep] = []
        total_tokens = 0
        base = _build_user_prompt(task)
        step_no = 0

        def next_step(
            phase: str, rationale: str, action: str, prompt: str, *, json_mode: bool = False
        ) -> str:
            nonlocal step_no, total_tokens
            step_no += 1
            out, tok = self._step(
                steps,
                step_no=step_no,
                phase=phase,
                rationale=rationale,
                action=action,
                model=model,
                prompt=prompt,
                json_mode=json_mode,
            )
            total_tokens += tok
            return out

        # Phase 1: PLAN
        next_step(
            "plan",
            "Decompose task into evidence inventory, branching strategy, and output schema.",
            "plan",
            base + "\n\n## Phase: PLAN\n"
            "Outline: (1) evidence to cite (2) branches to explore (3) validation checks.",
        )

        evidence_store: dict[str, Any] = {}
        if self.config.evidence_store == "structured" and task.input.abstracts:
            evidence_out = next_step(
                "retrieve",
                "Build structured evidence table before reasoning.",
                "evidence_store",
                base + "\n\n## Phase: EVIDENCE_STORE\n"
                'Return JSON: {"evidence": [{"id","claim","stance"}]} covering all abstract ids.',
                json_mode=True,
            )
            try:
                evidence_store = json.loads(evidence_out)
            except json.JSONDecodeError:
                evidence_store = {"raw": evidence_out}

        branch_context = ""
        if self.config.branch_policy != "none" and task.capability_tag.value == "HypothesisFork":
            if self.config.branch_policy == "sequential":
                # Sequential: explore one branch at a time, conditioning on prior
                branch_parts: list[str] = []
                prior = ""
                for bi in range(1, 3):
                    seq_prompt = (
                        base + f"\n\n## Phase: BRANCH_SEQ_{bi}\n"
                        "Propose exactly ONE new mechanistic branch as JSON: "
                        '{"branch": {"id","hypothesis","test"}} distinct from prior branches.'
                    )
                    if prior:
                        seq_prompt += f"\n\nPrior branches:\n{prior}"
                    bout = next_step(
                        "branch",
                        f"Sequential branch {bi}: condition on previous explorations.",
                        "branch_seq",
                        seq_prompt,
                        json_mode=True,
                    )
                    branch_parts.append(bout)
                    prior = "\n".join(branch_parts)
                branch_context = json.dumps(
                    {"sequential_branches": branch_parts}, ensure_ascii=False
                )
            else:
                branch_out = next_step(
                    "branch",
                    "Explore parallel mechanistic explanations before committing to "
                    "final hypotheses.",
                    "branch",
                    base + "\n\n## Phase: BRANCH\n"
                    "Propose 2-3 distinct branches as JSON: "
                    '{"branches": [{"id","hypothesis","test"}]}',
                    json_mode=True,
                )
                branch_context = branch_out

        # Phase: ACT (capability-specific)
        act_prompt = base + "\n\n## Phase: ACT\nProduce final answer JSON."
        if evidence_store:
            # 用 evidence_char_limit 截断注入，勿与 context_budget(max_tokens) 混用
            ev_blob = json.dumps(evidence_store, ensure_ascii=False)
            act_prompt += f"\n\nStructured evidence:\n{ev_blob[: self.config.evidence_char_limit]}"
        if branch_context:
            act_prompt += f"\n\nBranch exploration:\n{branch_context[:2000]}"

        if self.mock or not self.api_key:
            act_out = _mock_response(task)
            step_no += 1
            steps.append(
                TraceStep(
                    step=step_no,
                    phase="act",
                    rationale="Synthesize grounded JSON answer from plan and evidence.",
                    action="act",
                    output=act_out,
                    tokens_used=80,
                )
            )
            total_tokens += 80
        else:
            act_out = next_step(
                "act",
                "Synthesize grounded JSON answer from plan and evidence.",
                "act",
                act_prompt,
                json_mode=True,
            )

        # Phase: RECOVERY (retry_once | replan)
        if self.config.recovery != "none" and not _valid_json(act_out):
            if self.config.recovery == "replan":
                recover_prompt = (
                    base + "\n\n## Phase: REPLAN\nThe previous ACT output was invalid JSON. "
                    "Re-list required fields, pick evidence ids to cite, "
                    "then return corrected JSON only.\n"
                    f"Bad output:\n{act_out[:1500]}"
                )
                recover_rationale = "Replan then emit corrected JSON."
            else:
                recover_prompt = (
                    act_prompt + "\n\nPrevious output was invalid JSON. Return corrected JSON only."
                )
                recover_rationale = "Recover from malformed JSON output."
            if self.mock or not self.api_key:
                act_out = _mock_response(task)
                step_no += 1
                steps.append(
                    TraceStep(
                        step=step_no,
                        phase="recover",
                        rationale=recover_rationale,
                        action="replan" if self.config.recovery == "replan" else "recover",
                        output=act_out,
                        tokens_used=60,
                    )
                )
                total_tokens += 60
            else:
                act_out = next_step(
                    "recover",
                    recover_rationale,
                    "replan" if self.config.recovery == "replan" else "recover",
                    recover_prompt,
                    json_mode=True,
                )

        # Phase: VERIFY (ContradictionFind only, skip in fast mode)
        fast_mode = os.getenv("RHB_FAST", "0") == "1"
        if not fast_mode and task.capability_tag.value == "ContradictionFind":
            verify_prompt = (
                base + f"\n\n## Phase: VERIFY\nDraft answer:\n{act_out}\n\n"
                "Verify each contradiction cites at least two abstract ids. Return improved JSON."
            )
            if not self.mock and self.api_key:
                act_out = next_step(
                    "verify",
                    "Cross-check contradictions against cited evidence ids.",
                    "verify",
                    verify_prompt,
                    json_mode=True,
                )

        artifact = parse_artifact(act_out)
        artifact.task_id = task.task_id

        if (
            self.config.branch_policy == "parallel"
            and not artifact.branches
            and artifact.hypotheses
        ):
            artifact.branches = [
                {"id": f"b{i + 1}", "content": h} for i, h in enumerate(artifact.hypotheses[:3])
            ]

        return TaskTrace(
            task_id=task.task_id,
            model=model,
            harness=self.name,
            config=self.config,
            steps=steps,
            artifact=artifact,
            total_tokens=total_tokens,
            total_steps=len(steps),
        )


def _valid_json(text: str) -> bool:
    try:
        json.loads(text.strip())
        return True
    except json.JSONDecodeError:
        return bool(re.search(r"\{.*\}", text, flags=re.DOTALL))


def _mock_response_from_prompt(prompt: str) -> str:
    if "Phase: BRANCH_SEQ_" in prompt:
        return json.dumps(
            {"branch": {"id": "b_seq", "hypothesis": "sequential mechanism", "test": "ablation"}}
        )
    if "Phase: BRANCH" in prompt:
        return json.dumps(
            {
                "branches": [
                    {"id": "b1", "hypothesis": "architecture effect", "test": "ablation"},
                    {"id": "b2", "hypothesis": "data effect", "test": "matched baseline"},
                ]
            }
        )
    if "Phase: REPLAN" in prompt:
        return json.dumps({"replan": True, "note": "mock replan"})
    if "Phase: EVIDENCE_STORE" in prompt:
        return json.dumps({"evidence": [{"id": "A1", "claim": "mock", "stance": "support"}]})
    required_match = re.search(r"Required JSON fields\n(.+)", prompt)
    fields = []
    if required_match:
        fields = [f.strip() for f in required_match.group(1).split(",")]
    return json.dumps({f: [f"mock_{f}"] if f.endswith("s") else f"mock_{f}" for f in fields})

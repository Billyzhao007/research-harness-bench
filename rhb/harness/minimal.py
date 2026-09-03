"""Minimal harness: single-shot act, no plan/branch/retrieve/verify phases."""

from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI

from rhb.config import load_dotenv
from rhb.graders.rule import parse_artifact
from rhb.harness.base import BaseHarness
from rhb.harness.reference import _build_user_prompt, _mock_response
from rhb.tasks.schema import HarnessConfig, ResearchTask, TaskTrace, TraceStep
from rhb.token_budget import TokenBudgetExceeded, check_budget, record_usage

load_dotenv()

SYSTEM_PROMPT = """You are a minimal research agent.
Return valid JSON only (no markdown fences). Ground claims in abstract [ID] tags when present."""


class MinimalHarness(BaseHarness):
    """Baseline: one ACT call. Ignores branch/evidence-store phases; respects recovery lightly."""

    name = "minimal"

    def __init__(
        self,
        config: HarnessConfig | None = None,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        mock: bool = False,
    ) -> None:
        # Force none-branch / inline for true minimal; keep recovery from config
        cfg = config or HarnessConfig()
        cfg = cfg.model_copy(
            update={
                "branch_policy": "none",
                "evidence_store": "inline",
            }
        )
        super().__init__(cfg)
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
        self.mock = mock or os.getenv("RHB_MOCK", "0") == "1"

    def _client(self) -> OpenAI:
        kwargs: dict[str, Any] = {"api_key": self.api_key or "dummy"}
        if self.base_url:
            kwargs["base_url"] = self.base_url
        return OpenAI(**kwargs)

    def _call_llm(self, model: str, user_prompt: str) -> tuple[str, int]:
        if self.mock or not self.api_key:
            # Parse capability from prompt via task passed separately — use empty fallback
            return "{}", 50

        if os.getenv("RHB_TOKEN_ENFORCE", "1") == "1":
            try:
                check_budget(estimated=4_000)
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
            "response_format": {"type": "json_object"},
            "max_tokens": self.config.context_budget,
        }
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
            record_usage(tokens, source="minimal_harness", detail=f"model={model}")
        return content, tokens

    def run_task(self, task: ResearchTask, *, model: str) -> TaskTrace:
        steps: list[TraceStep] = []
        base = _build_user_prompt(task)
        prompt = base + "\n\n## Phase: ACT\nProduce final answer JSON in one shot."

        if self.mock or not self.api_key:
            act_out = _mock_response(task)
            tokens = 80
        else:
            act_out, tokens = self._call_llm(model, prompt)

        steps.append(
            TraceStep(
                step=1,
                phase="act",
                rationale="Single-shot answer without multi-phase scaffolding.",
                action="act",
                output=act_out,
                tokens_used=tokens,
            )
        )
        total_tokens = tokens

        # Light recovery: one retry if invalid JSON
        if self.config.recovery in ("retry_once", "replan") and not _valid_json(act_out):
            if self.mock or not self.api_key:
                act_out = _mock_response(task)
                tok = 40
            else:
                recover = (
                    prompt + "\n\nPrevious output was invalid JSON. Return corrected JSON only."
                )
                if self.config.recovery == "replan":
                    recover = (
                        base + "\n\n## Phase: REPLAN\n"
                        "Re-outline required fields, then return corrected JSON only."
                        + f"\n\nBad output was:\n{act_out[:1500]}"
                    )
                act_out, tok = self._call_llm(model, recover)
            steps.append(
                TraceStep(
                    step=2,
                    phase="recover",
                    rationale="Recover malformed JSON (minimal).",
                    action="recover",
                    output=act_out,
                    tokens_used=tok,
                )
            )
            total_tokens += tok

        artifact = parse_artifact(act_out)
        artifact.task_id = task.task_id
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
        import re

        return bool(re.search(r"\{.*\}", text, flags=re.DOTALL))

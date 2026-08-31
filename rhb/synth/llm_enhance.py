from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI

from rhb.config import get_llm_client_config
from rhb.tasks.schema import ResearchTask
from rhb.token_budget import TokenBudgetExceeded, check_budget, record_usage


ENHANCE_PROMPT = """You are a research benchmark data engineer. Enhance the benchmark task JSON below.

Requirements:
1. Keep task_id, capability_tag, difficulty, variant, oracle fields unchanged
2. Enrich background/question/abstracts to read like realistic arXiv-style research text
3. Abstracts MUST be a list of strings, each formatted: "[EVIDENCE_ID] full abstract text..."
4. evidence_ids in oracle must appear as [ID] prefixes inside abstract strings
5. For ContradictionFind: preserve planted contradiction semantics
6. Return the COMPLETE task object as JSON (not a wrapper)

Input:
{task_json}
"""


def _client() -> tuple[OpenAI, str]:
    cfg = get_llm_client_config()
    if not cfg["api_key"]:
        raise RuntimeError("OPENAI_API_KEY not set; copy .env.example to .env")
    kwargs: dict[str, Any] = {"api_key": cfg["api_key"]}
    if cfg["base_url"]:
        kwargs["base_url"] = cfg["base_url"]
    return OpenAI(**kwargs), cfg["model"]


def _normalize_abstracts(abstracts: Any, task_id: str) -> list[str]:
    """Coerce LLM abstracts (list[str] | list[dict] | dict[id, text|dict]) → list[str]."""
    if abstracts is None:
        return []
    # LLM 偶发返回 dict 而非 list：{"EM-E01-A1": "…"} 或 {"0": {"id","text"}}
    if isinstance(abstracts, dict):
        items: list[Any] = []
        for key, val in abstracts.items():
            if isinstance(val, dict):
                merged = dict(val)
                merged.setdefault("id", merged.get("id") or key)
                items.append(merged)
            else:
                items.append({"id": str(key), "text": str(val)})
        abstracts = items
    elif isinstance(abstracts, str):
        abstracts = [abstracts]
    elif not isinstance(abstracts, list):
        abstracts = [abstracts]

    normalized: list[str] = []
    for i, item in enumerate(abstracts):
        if isinstance(item, str):
            normalized.append(item)
        elif isinstance(item, dict):
            eid = str(item.get("id", f"{task_id}-A{i+1}"))
            text = str(item.get("text", item.get("content", item.get("abstract", ""))))
            if not text:
                # 避免把整个 dict 丢进 pydantic 前未转字符串
                rest = {k: v for k, v in item.items() if k not in ("id",)}
                text = json.dumps(rest, ensure_ascii=False) if rest else ""
            if text.startswith("["):
                normalized.append(text)
            else:
                normalized.append(f"[{eid}] {text}".strip())
        else:
            normalized.append(str(item))
    return normalized


def _normalize_task_dict(data: dict[str, Any], original: ResearchTask) -> dict[str, Any]:
    # Fill missing required fields from original
    for key in ("task_id", "capability_tag", "difficulty", "variant"):
        if key not in data or not data[key]:
            data[key] = getattr(original, key)
            if key == "capability_tag":
                data[key] = original.capability_tag.value

    if "input" not in data or not isinstance(data["input"], dict):
        data["input"] = original.input.model_dump()
    else:
        inp = data["input"]
        # 始终归一 abstracts（含缺失键 → 空列表，再回填 original 若为空且原有）
        raw_abs = inp.get("abstracts", original.input.abstracts)
        inp["abstracts"] = _normalize_abstracts(raw_abs, original.task_id)
        if not inp["abstracts"] and original.input.abstracts:
            inp["abstracts"] = list(original.input.abstracts)
        for k in ("background", "question"):
            if k not in inp or not inp[k]:
                inp[k] = getattr(original.input, k)

    if "oracle" not in data or not isinstance(data["oracle"], dict):
        data["oracle"] = original.oracle.model_dump()

    if "rubric_weights" not in data:
        data["rubric_weights"] = original.rubric_weights.model_dump()

    data["metadata"] = {**original.metadata, **data.get("metadata", {}), "enhance_status": "llm_enhanced"}
    return data


def enhance_task(task: ResearchTask, *, model: str | None = None, timeout: float = 120.0) -> ResearchTask:
    if os.getenv("RHB_TOKEN_ENFORCE", "1") == "1":
        check_budget(estimated=12_000)
    client, default_model = _client()
    model = model or default_model
    prompt = ENHANCE_PROMPT.format(task_json=task.model_dump_json(indent=2))
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"},
        timeout=timeout,
    )
    content = resp.choices[0].message.content or "{}"
    usage = getattr(resp, "usage", None)
    tokens = int(getattr(usage, "total_tokens", 0) or 0)
    if os.getenv("RHB_TOKEN_ENFORCE", "1") == "1" and tokens > 0:
        record_usage(tokens, source="enhance", detail=task.task_id)
    data = json.loads(content)
    # unwrap if model returns {"task": {...}}
    if "task" in data and isinstance(data["task"], dict):
        data = data["task"]
    if "task_id" not in data and len(data) == 1:
        only_val = next(iter(data.values()))
        if isinstance(only_val, dict) and "task_id" in only_val:
            data = only_val

    data = _normalize_task_dict(data, task)
    return ResearchTask.model_validate(data)

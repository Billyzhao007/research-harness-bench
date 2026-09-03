"""llm_enhance abstracts 归一：list[dict] / dict[id→text] 均应变成 list[str]。"""

from __future__ import annotations

from rhb.synth.generate import generate_tasks
from rhb.synth.llm_enhance import _normalize_abstracts, _normalize_task_dict
from rhb.tasks.schema import ResearchTask


def test_normalize_list_of_dict_abstracts():
    task = next(t for t in generate_tasks() if t.task_id.startswith("EM-"))
    raw = [
        {"id": "EM-X-A1", "text": "First abstract about method A."},
        {"id": "EM-X-A2", "content": "Second abstract about method B."},
    ]
    out = _normalize_abstracts(raw, task.task_id)
    assert len(out) == 2
    assert out[0].startswith("[EM-X-A1]")
    assert out[1].startswith("[EM-X-A2]")
    ResearchTask.model_validate(
        _normalize_task_dict(
            {
                "input": {
                    "abstracts": raw,
                    "background": task.input.background,
                    "question": task.input.question,
                }
            },
            task,
        )
    )


def test_normalize_dict_keyed_abstracts():
    task = next(t for t in generate_tasks() if t.task_id.startswith("HF-"))
    raw = {
        "HF-X-A1": "Alpha findings under protocol P.",
        "HF-X-A2": {"text": "Beta findings with matched compute."},
    }
    out = _normalize_abstracts(raw, task.task_id)
    assert len(out) == 2
    assert all(isinstance(x, str) for x in out)
    assert out[0].startswith("[HF-X-A1]")

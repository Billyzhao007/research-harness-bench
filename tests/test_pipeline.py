from __future__ import annotations

import json

from rhb.graders.rule import grade_task, parse_artifact
from rhb.harness.reference import ReferenceHarness
from rhb.synth.generate import generate_tasks, split_tasks
from rhb.tasks.loader import load_tasks, save_tasks
from rhb.tasks.schema import CapabilityTag


def test_generate_36_tasks():
    tasks = generate_tasks()
    assert len(tasks) == 36
    caps = {t.capability_tag for t in tasks}
    assert caps == set(CapabilityTag)


def test_split_dev_test():
    tasks = generate_tasks()
    dev, test = split_tasks(tasks)
    assert len(dev) == 27
    assert len(test) == 9
    assert all(t.variant == 4 for t in test)


def test_task_roundtrip(tmp_path):
    tasks = generate_tasks(variants=1)
    path = tmp_path / "tasks.jsonl"
    save_tasks(tasks[:3], path)
    loaded = load_tasks(path)
    assert len(loaded) == 3
    assert loaded[0].task_id == tasks[0].task_id


def test_reference_harness_mock():
    task = generate_tasks(variants=1)[0]
    harness = ReferenceHarness(mock=True)
    trace = harness.run_task(task, model="mock")
    assert trace.total_steps >= 2
    assert trace.artifact.structured


def test_grader_scores():
    task = next(t for t in generate_tasks() if t.capability_tag == CapabilityTag.CONTRADICTION_FIND)
    harness = ReferenceHarness(mock=True)
    trace = harness.run_task(task, model="mock")
    scores = grade_task(task, trace)
    assert 0.0 <= scores.overall <= 1.0
    assert scores.task_success > 0


def test_minimal_harness_mock():
    from rhb.harness.minimal import MinimalHarness

    task = generate_tasks(variants=1)[0]
    harness = MinimalHarness(mock=True)
    trace = harness.run_task(task, model="mock")
    assert trace.harness == "minimal"
    assert trace.total_steps >= 1
    assert trace.artifact.structured


def test_sequential_branch_mock():
    from rhb.tasks.schema import HarnessConfig

    task = next(
        t for t in generate_tasks(variants=1) if t.capability_tag == CapabilityTag.HYPOTHESIS_FORK
    )
    harness = ReferenceHarness(
        config=HarnessConfig(branch_policy="sequential", recovery="replan"), mock=True
    )
    trace = harness.run_task(task, model="mock")
    assert any(s.phase == "branch" for s in trace.steps)
    assert trace.artifact.structured


def test_parse_artifact_json():
    raw = json.dumps({"hypotheses": ["h1", "h2"], "validation_steps": ["v1"], "rationale": "r"})
    art = parse_artifact(raw)
    assert len(art.hypotheses) == 2

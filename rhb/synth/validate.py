from __future__ import annotations

import re

from rhb.tasks.schema import CapabilityTag, ResearchTask


def validate_task(task: ResearchTask) -> list[str]:
    """Return list of validation errors; empty means pass."""
    errors: list[str] = []

    if not task.input.background.strip():
        errors.append("empty background")
    if not task.input.question.strip():
        errors.append("empty question")

    abstract_ids = set(re.findall(r"\[([A-Za-z0-9_-]+)\]", " ".join(task.input.abstracts)))
    for eid in task.oracle.evidence_ids:
        if eid not in abstract_ids and task.input.abstracts:
            errors.append(f"oracle evidence_id {eid} missing from abstracts")

    if (
        task.capability_tag == CapabilityTag.HYPOTHESIS_FORK
        and len(task.oracle.required_fields) < 3
    ):
        errors.append("HypothesisFork needs >=3 required fields")

    if (
        task.capability_tag == CapabilityTag.CONTRADICTION_FIND
        and len(task.oracle.contradiction_points) < 1
    ):
        errors.append("ContradictionFind needs contradiction_points")
        if len(task.input.abstracts) < 2:
            errors.append("ContradictionFind needs >=2 abstracts")

    if task.capability_tag == CapabilityTag.EVIDENCE_MERGE and len(task.input.abstracts) < 2:
        errors.append("EvidenceMerge needs >=2 abstracts")

    return errors

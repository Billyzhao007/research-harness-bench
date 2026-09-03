#!/usr/bin/env python3
"""Export PawBench-compatible task slice from RHB dataset."""

from __future__ import annotations

import json
from pathlib import Path

from rhb.tasks.loader import load_tasks


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    tasks = load_tasks(root / "data" / "dev" / "tasks.jsonl")

    # pick 4 tasks per capability (one per difficulty for v1, plus one extra medium)
    selected = []
    for cap in ("HypothesisFork", "EvidenceMerge", "ContradictionFind"):
        cap_tasks = [t for t in tasks if t.capability_tag.value == cap]
        by_diff = {t.difficulty.value: t for t in cap_tasks}
        for diff in ("easy", "medium", "hard"):
            if diff in by_diff:
                selected.append(by_diff[diff])
        # add one more medium variant if available
        medium_variants = [
            t for t in cap_tasks if t.difficulty.value == "medium" and t.variant == 2
        ]
        if medium_variants:
            selected.append(medium_variants[0])

    out = root / "contrib" / "pawbench" / "tasks_slice.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for task in selected:
            f.write(json.dumps(task.model_dump(mode="json"), ensure_ascii=False) + "\n")

    print(f"Exported {len(selected)} tasks -> {out}")


if __name__ == "__main__":
    main()

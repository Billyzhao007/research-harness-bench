#!/usr/bin/env python3
"""Sample 60-item human-eval pack (offline, no API)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rhb.tasks.loader import load_tasks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gold", default="data/v2/gold_50.jsonl")
    parser.add_argument("--fallback", default="data/dev/tasks.jsonl")
    parser.add_argument("--out", default="data/human_eval/pack_60.jsonl")
    args = parser.parse_args()

    path = Path(args.gold)
    if not path.exists():
        path = Path(args.fallback)
    tasks = load_tasks(path)

    # Prefer diversity: cycle capabilities
    by_cap: dict[str, list] = {}
    for t in tasks:
        by_cap.setdefault(t.capability_tag.value, []).append(t)

    selected = []
    caps = list(by_cap.keys()) or ["HypothesisFork"]
    i = 0
    while len(selected) < 60:
        cap = caps[i % len(caps)]
        pool = by_cap.get(cap) or tasks
        t = pool[(i // len(caps)) % len(pool)]
        selected.append(t)
        i += 1
        if i > 500:
            break

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for idx, t in enumerate(selected[:60], start=1):
            row = {
                "sample_id": f"HE-{idx:03d}",
                "task_id": t.task_id,
                "capability_tag": t.capability_tag.value,
                "difficulty": t.difficulty.value,
                "question": t.input.question,
                "background": t.input.background,
                "abstracts": t.input.abstracts,
                "model_output": "",
                "labels": {
                    "task_success": None,
                    "evidence_grounding": None,
                    "branch_utility": None,
                    "notes": "",
                },
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {min(60, len(selected))} samples → {out}")


if __name__ == "__main__":
    main()

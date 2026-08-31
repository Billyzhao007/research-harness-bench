#!/usr/bin/env python3
"""Generate per-model evaluation reports with capability/difficulty breakdown."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rhb.graders.report import load_results, write_report
from rhb.tasks.loader import load_tasks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", default="dev")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--results-dir", default="results")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    tasks = load_tasks(root / args.data_dir / args.split / "tasks.jsonl")
    task_meta = {
        t.task_id: {
            "capability_tag": t.capability_tag.value,
            "difficulty": t.difficulty.value,
        }
        for t in tasks
    }

    split_dir = root / args.results_dir / args.split
    if not split_dir.exists():
        print(f"No results at {split_dir}")
        return

    for model_dir in sorted(split_dir.iterdir()):
        result_file = model_dir / "results.json"
        if not result_file.exists():
            continue
        results = load_results(result_file)
        out = root / "results" / "reports" / args.split / f"{model_dir.name}.md"
        write_report(
            results,
            task_meta,
            out,
            model=model_dir.name,
            harness=results[0].harness if results else "reference",
        )
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""LLM-enhance synthetic tasks with quality validation."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from rhb.config import load_dotenv
from rhb.synth.generate import generate_tasks, split_tasks
from rhb.synth.llm_enhance import enhance_task
from rhb.synth.validate import validate_task
from rhb.tasks.loader import save_tasks


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="data/enhanced")
    parser.add_argument("--limit", type=int, default=0, help="0 = all tasks")
    parser.add_argument("--sleep", type=float, default=1.0, help="seconds between API calls")
    parser.add_argument(
        "--only-capability", choices=["HypothesisFork", "EvidenceMerge", "ContradictionFind"]
    )
    args = parser.parse_args()

    tasks = generate_tasks()
    if args.only_capability:
        tasks = [t for t in tasks if t.capability_tag.value == args.only_capability]
    if args.limit > 0:
        tasks = tasks[: args.limit]

    enhanced = []
    failed = []
    for i, task in enumerate(tasks, 1):
        print(f"[{i}/{len(tasks)}] enhancing {task.task_id}...")
        try:
            new_task = enhance_task(task)
            errs = validate_task(new_task)
            if errs:
                print(f"  validation failed: {errs}; keeping original")
                new_task = task
                new_task.metadata["enhance_status"] = "validation_fallback"
            else:
                new_task.metadata["enhance_status"] = "llm_enhanced"
            enhanced.append(new_task)
        except Exception as exc:  # noqa: BLE001
            print(f"  error: {exc}; keeping original")
            task.metadata["enhance_status"] = "error_fallback"
            failed.append({"task_id": task.task_id, "error": str(exc)})
            enhanced.append(task)
        time.sleep(args.sleep)

    dev, test = split_tasks(enhanced)
    out = Path(args.output_dir)
    save_tasks(dev, out / "dev" / "tasks.jsonl")
    save_tasks(test, out / "test" / "tasks.jsonl")
    (out / "enhance_log.json").write_text(
        json.dumps({"failed": failed, "total": len(enhanced)}, indent=2),
        encoding="utf-8",
    )
    print(f"Enhanced {len(enhanced)} tasks -> {out}")


if __name__ == "__main__":
    main()

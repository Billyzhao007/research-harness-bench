#!/usr/bin/env python3
"""Enhance only tasks that benefit most from LLM (abstract-heavy capabilities)."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from rhb.config import load_dotenv
from rhb.synth.generate import generate_tasks, split_tasks
from rhb.synth.llm_enhance import enhance_task
from rhb.synth.validate import validate_task
from rhb.tasks.loader import save_tasks
from rhb.tasks.schema import CapabilityTag
from rhb.token_budget import TokenBudgetExceeded, load_ledger

load_dotenv()

ABSTRACT_CAPS = {CapabilityTag.EVIDENCE_MERGE, CapabilityTag.CONTRADICTION_FIND}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="data/enhanced_partial")
    parser.add_argument("--max-llm", type=int, default=0, help="Max LLM calls (0=all)")
    parser.add_argument("--split-tasks", action="store_true", help="Write dev/test splits")
    parser.add_argument("--sleep", type=float, default=0.3)
    args = parser.parse_args()

    tasks = generate_tasks()
    enhanced = []
    llm_calls = 0
    for i, task in enumerate(tasks, 1):
        if task.capability_tag in ABSTRACT_CAPS:
            if args.max_llm and llm_calls >= args.max_llm:
                task.metadata["enhance_status"] = "template_pending"
                enhanced.append(task)
                continue
            ledger = load_ledger()
            if ledger.remaining < 12_000:
                print(
                    f"Token budget low ({ledger.remaining:,} remaining), stopping enhance.",
                    flush=True,
                )
                task.metadata["enhance_status"] = "budget_skip"
                enhanced.append(task)
                continue
            print(
                f"[{i}/{len(tasks)}] LLM enhance {task.task_id}... "
                f"(remaining {ledger.remaining:,})",
                flush=True,
            )
            try:
                new_task = enhance_task(task)
                errs = validate_task(new_task)
                if errs:
                    print(f"  validation failed: {errs}")
                    task.metadata["enhance_status"] = "validation_fallback"
                    enhanced.append(task)
                else:
                    enhanced.append(new_task)
            except TokenBudgetExceeded as exc:
                print(f"  budget stop: {exc}", flush=True)
                task.metadata["enhance_status"] = "budget_exceeded"
                enhanced.append(task)
                break
            except Exception as exc:  # noqa: BLE001
                print(f"  fallback: {exc}", flush=True)
                task.metadata["enhance_status"] = "error_fallback"
                enhanced.append(task)
            llm_calls += 1
            # checkpoint after each LLM call
            ckpt = Path(args.output_dir) / "checkpoint.jsonl"
            ckpt.parent.mkdir(parents=True, exist_ok=True)
            with ckpt.open("a", encoding="utf-8") as f:
                import json

                f.write(json.dumps(enhanced[-1].model_dump(mode="json"), ensure_ascii=False) + "\n")
            time.sleep(args.sleep)
        else:
            task.metadata["enhance_status"] = "template"
            enhanced.append(task)

    if args.split_tasks:
        dev, test = split_tasks(enhanced)
        out = Path(args.output_dir)
        save_tasks(dev, out / "dev" / "tasks.jsonl")
        save_tasks(test, out / "test" / "tasks.jsonl")
        print(f"Saved {len(enhanced)} tasks -> {out}", flush=True)
    else:
        out = Path(args.output_dir) / "dev"
        save_tasks([t for t in enhanced if t.variant != 4], out / "tasks.jsonl")
        print(f"Saved partial dev tasks -> {out / 'tasks.jsonl'}", flush=True)


if __name__ == "__main__":
    main()

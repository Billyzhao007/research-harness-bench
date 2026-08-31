#!/usr/bin/env python3
"""Merge LLM-enhanced tasks into full template dataset by task_id."""

from __future__ import annotations

import argparse
from pathlib import Path

from rhb.tasks.loader import load_tasks, save_tasks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-dir", default="data")
    parser.add_argument("--enhanced-dir", default="data/enhanced_partial")
    parser.add_argument("--output-dir", default="data/enhanced")
    parser.add_argument("--split", default="dev")
    args = parser.parse_args()

    base = load_tasks(Path(args.base_dir) / args.split / "tasks.jsonl")
    enhanced_path = Path(args.enhanced_dir) / args.split / "tasks.jsonl"
    overrides = {}
    if enhanced_path.exists():
        overrides = {t.task_id: t for t in load_tasks(enhanced_path)}

    merged = [overrides.get(t.task_id, t) for t in base]
    out = Path(args.output_dir) / args.split
    save_tasks(merged, out / "tasks.jsonl")
    print(f"Merged {len(overrides)} overrides into {len(merged)} tasks -> {out / 'tasks.jsonl'}")


if __name__ == "__main__":
    main()

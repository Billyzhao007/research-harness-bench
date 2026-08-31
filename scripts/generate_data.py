#!/usr/bin/env python3
"""Generate synthetic benchmark tasks and write JSONL splits."""

from __future__ import annotations

import argparse
from pathlib import Path

from rhb.synth.generate import generate_tasks, split_tasks
from rhb.tasks.loader import save_tasks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="data")
    parser.add_argument("--variants", type=int, default=4)
    args = parser.parse_args()

    tasks = generate_tasks(variants=args.variants)
    dev, test = split_tasks(tasks)

    out = Path(args.output_dir)
    save_tasks(dev, out / "dev" / "tasks.jsonl")
    save_tasks(test, out / "test" / "tasks.jsonl")

    print(f"Generated {len(tasks)} tasks -> dev={len(dev)}, test={len(test)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Export RHB tasks to HuggingFace dataset card + JSON files."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from rhb.tasks.loader import load_tasks


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    hf_dir = root / "data" / "hf_export"
    if hf_dir.exists():
        shutil.rmtree(hf_dir)
    hf_dir.mkdir(parents=True)

    for split in ("dev", "test"):
        tasks = load_tasks(root / "data" / split / "tasks.jsonl")
        records = [t.model_dump(mode="json") for t in tasks]
        (hf_dir / f"{split}.json").write_text(
            json.dumps(records, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    readme = """---
license: mit
task_categories:
- text-generation
- question-answering
language:
- en
tags:
- agent
- benchmark
- research
- harness
size_categories:
- n<1K
---

# ResearchHarness-Bench Dataset

Synthetic tasks for evaluating research-oriented agent harnesses.

## Splits

- `dev.json`: development/evaluation split
- `test.json`: held-out test split (variant 4 per capability×difficulty)

## Capabilities

- HypothesisFork
- EvidenceMerge
- ContradictionFind

## Citation

```bibtex
@misc{researchharnessbench2026,
  title={ResearchHarness-Bench: Evaluating Research-Oriented Agent Harnesses},
  year={2026}
}
```
"""
    (hf_dir / "README.md").write_text(readme, encoding="utf-8")
    print(f"HF export ready at {hf_dir}")


if __name__ == "__main__":
    main()

from __future__ import annotations

import json
from pathlib import Path

from rhb.tasks.schema import ResearchTask


def load_tasks(path: str | Path) -> list[ResearchTask]:
    path = Path(path)
    tasks: list[ResearchTask] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            tasks.append(ResearchTask.model_validate_json(line))
    return tasks


def save_tasks(tasks: list[ResearchTask], path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for task in tasks:
            f.write(json.dumps(task.model_dump(mode="json"), ensure_ascii=False) + "\n")

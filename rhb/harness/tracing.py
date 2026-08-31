from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from rhb.tasks.schema import TaskTrace


def write_trace(trace: TaskTrace, output_dir: str | Path) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{trace.task_id}.trace.jsonl"
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "trace": trace.model_dump(mode="json"),
    }
    with path.open("w", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path


def append_trace(trace: TaskTrace, output_file: str | Path) -> None:
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "trace": trace.model_dump(mode="json"),
    }
    with output_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

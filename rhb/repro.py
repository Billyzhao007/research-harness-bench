"""Reproducibility manifest — hardware/software pins for eval runs."""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def _pkg_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def _git_info() -> dict[str, str | None]:
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL, text=True
        ).strip()
        branch = subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=ROOT,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        dirty = subprocess.call(["git", "diff", "--quiet"], cwd=ROOT) != 0
        return {"commit": commit, "branch": branch, "dirty": str(dirty)}
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {"commit": None, "branch": None, "dirty": None}


def file_sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def collect_manifest(
    *,
    split: str,
    model: str,
    harness: str,
    harness_config: dict[str, Any],
    data_path: Path,
    mock: bool,
    extra_env: dict[str, str] | None = None,
) -> dict[str, Any]:
    import os

    import rhb

    env_keys = [
        "RHB_FAST",
        "RHB_MOCK",
        "RHB_TOKEN_ENFORCE",
        "OPENAI_BASE_URL",
        "RHB_DATA_DIR",
    ]
    env_snapshot = {k: os.getenv(k) for k in env_keys if os.getenv(k) is not None}
    # Never record API keys
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "mock": mock,
        "run": {
            "split": split,
            "model": model,
            "harness": harness,
            "harness_config": harness_config,
        },
        "software": {
            "rhb_version": getattr(rhb, "__version__", "unknown"),
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "openai": _pkg_version("openai"),
            "pydantic": _pkg_version("pydantic"),
        },
        "git": _git_info(),
        "data": {
            "tasks_path": str(data_path.relative_to(ROOT))
            if data_path.is_relative_to(ROOT)
            else str(data_path),
            "tasks_sha256": file_sha256(data_path),
            "task_count": sum(
                1 for ln in data_path.read_text(encoding="utf-8").splitlines() if ln.strip()
            )
            if data_path.exists()
            else 0,
        },
        "llm_defaults": {
            "temperature": 0.2,
            "timeout_s": 120.0,
            "note": "reference + minimal harness use temperature=0.2; set via harness code",
        },
        "env": env_snapshot,
        "extra_env": extra_env or {},
    }


def write_manifest(manifest: dict[str, Any], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "run_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path

"""Prevent duplicate concurrent API eval processes."""

from __future__ import annotations

import os
from pathlib import Path

LOCK_PATH = Path(__file__).resolve().parents[1] / "results" / ".eval.lock"


class EvalLockError(Exception):
    pass


def acquire_lock() -> None:
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    if LOCK_PATH.exists():
        pid = LOCK_PATH.read_text(encoding="utf-8").strip()
        # stale lock check: if pid not running, remove
        try:
            os.kill(int(pid), 0)
            raise EvalLockError(
                f"Another eval is running (pid={pid}). "
                "Stop it first to avoid duplicate token usage."
            )
        except (OSError, ValueError):
            LOCK_PATH.unlink(missing_ok=True)
    LOCK_PATH.write_text(str(os.getpid()), encoding="utf-8")


def release_lock() -> None:
    if LOCK_PATH.exists():
        try:
            if LOCK_PATH.read_text(encoding="utf-8").strip() == str(os.getpid()):
                LOCK_PATH.unlink()
        except OSError:
            pass

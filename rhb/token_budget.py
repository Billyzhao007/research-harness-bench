"""Nightly token budget tracking (GMT+8 21:00–09:00 window)."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Shanghai")
DEFAULT_BUDGET = 100_000_000  # 100M bidirectional tokens per night
LEDGER_PATH = Path(__file__).resolve().parents[1] / "results" / "token_ledger.json"


@dataclass
class TokenLedger:
    window_start: str
    window_end: str
    budget: int
    used: int = 0
    calls: int = 0
    events: list[dict] = field(default_factory=list)

    @property
    def remaining(self) -> int:
        return max(0, self.budget - self.used)

    def record(self, tokens: int, *, source: str, detail: str = "") -> None:
        if tokens <= 0:
            return
        self.used += tokens
        self.calls += 1
        self.events.append(
            {
                "ts": datetime.now(TZ).isoformat(),
                "tokens": tokens,
                "source": source,
                "detail": detail,
                "cumulative": self.used,
            }
        )
        self._save()

    def _save(self) -> None:
        LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
        LEDGER_PATH.write_text(
            json.dumps(
                {
                    "window_start": self.window_start,
                    "window_end": self.window_end,
                    "budget": self.budget,
                    "used": self.used,
                    "remaining": self.remaining,
                    "calls": self.calls,
                    "usage_pct": round(self.used / self.budget * 100, 4) if self.budget else 0,
                    "events": self.events[-200:],  # keep last 200 events
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )


def nightly_window(now: datetime | None = None) -> tuple[datetime, datetime]:
    """Return (start, end) for current nightly window in GMT+8."""
    now = now or datetime.now(TZ)
    t = now.time()
    if t >= time(21, 0):
        start = now.replace(hour=21, minute=0, second=0, microsecond=0)
        end = (start + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
    elif t < time(9, 0):
        end = now.replace(hour=9, minute=0, second=0, microsecond=0)
        start = (end - timedelta(days=1)).replace(hour=21, minute=0, second=0, microsecond=0)
    else:
        # daytime: next window starts tonight
        start = now.replace(hour=21, minute=0, second=0, microsecond=0)
        end = (start + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
    return start, end


def get_budget() -> int:
    return int(os.getenv("RHB_NIGHTLY_TOKEN_BUDGET", str(DEFAULT_BUDGET)))


def load_ledger() -> TokenLedger:
    start, end = nightly_window()
    budget = get_budget()
    if LEDGER_PATH.exists():
        data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
        if data.get("window_start") == start.isoformat():
            return TokenLedger(
                window_start=data["window_start"],
                window_end=data["window_end"],
                budget=data.get("budget", budget),
                used=data.get("used", 0),
                calls=data.get("calls", 0),
                events=data.get("events", []),
            )
    return TokenLedger(
        window_start=start.isoformat(),
        window_end=end.isoformat(),
        budget=budget,
    )


class TokenBudgetExceeded(Exception):
    pass


def check_budget(estimated: int = 0) -> TokenLedger:
    ledger = load_ledger()
    if ledger.used + estimated > ledger.budget:
        raise TokenBudgetExceeded(
            "Token budget exceeded: "
            f"used={ledger.used:,} + est={estimated:,} > budget={ledger.budget:,}"
        )
    return ledger


def record_usage(tokens: int, *, source: str, detail: str = "") -> TokenLedger:
    ledger = load_ledger()
    ledger.record(tokens, source=source, detail=detail)
    if ledger.used > ledger.budget:
        raise TokenBudgetExceeded(
            f"Token budget exceeded after call: used={ledger.used:,} > budget={ledger.budget:,}"
        )
    return ledger

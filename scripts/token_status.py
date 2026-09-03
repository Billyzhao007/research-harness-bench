#!/usr/bin/env python3
"""Show current nightly token usage and budget."""

from __future__ import annotations

import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

from rhb.config import load_dotenv
from rhb.token_budget import LEDGER_PATH, get_budget, load_ledger, nightly_window

load_dotenv()
TZ = ZoneInfo("Asia/Shanghai")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Reset ledger for current window")
    args = parser.parse_args()

    if args.reset and LEDGER_PATH.exists():
        LEDGER_PATH.unlink()
        print("Ledger reset.")

    start, end = nightly_window()
    ledger = load_ledger()
    now = datetime.now(TZ)

    print(f"Time now (GMT+8): {now.strftime('%Y-%m-%d %H:%M')}")
    print(f"Nightly window:   {start.strftime('%m-%d %H:%M')} – {end.strftime('%m-%d %H:%M')}")
    print(f"Budget:           {ledger.budget:,} tokens (bidirectional)")
    print(f"Used:             {ledger.used:,} ({ledger.used/ledger.budget*100:.2f}%)")
    print(f"Remaining:        {ledger.remaining:,}")
    print(f"API calls:        {ledger.calls}")
    if ledger.events:
        from collections import defaultdict
        import re

        by_model: dict[str, int] = defaultdict(int)
        for ev in ledger.events:
            detail = ev.get("detail", "")
            m = re.search(r"model=([^\s,]+)", detail)
            if m:
                by_model[m.group(1)] += int(ev.get("tokens", 0))
        if by_model:
            print("By model:")
            for name, tok in sorted(by_model.items(), key=lambda x: -x[1]):
                print(f"  {name}: {tok:,}")
    if LEDGER_PATH.exists():
        print(f"Ledger:           {LEDGER_PATH}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Backfill token ledger from existing trace files."""

from __future__ import annotations

import json
from pathlib import Path

from rhb.config import load_dotenv
from rhb.token_budget import load_ledger, record_usage

load_dotenv()


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    ledger = load_ledger()
    if ledger.used > 0:
        print(f"Ledger already has {ledger.used:,} tokens recorded. Use --force to add traces.")
        return

    total = 0
    for trace_file in root.glob("results/**/traces.jsonl"):
        for line in trace_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            data = json.loads(line)
            trace = data.get("trace", data)
            tokens = int(trace.get("total_tokens", 0) or 0)
            if tokens > 0:
                record_usage(tokens, source="backfill", detail=str(trace_file))
                total += tokens

    ledger = load_ledger()
    print(f"Backfilled {total:,} tokens from traces. Ledger: {ledger.used:,}/{ledger.budget:,}")


if __name__ == "__main__":
    main()

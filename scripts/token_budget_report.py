#!/usr/bin/env python3
"""Print token budget estimate for the frozen API eval matrix."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass


@dataclass
class Cell:
    name: str
    split: str
    tasks: int
    calls_per_task: float
    tokens_per_call: int
    runs: int = 1

    @property
    def tokens(self) -> int:
        return int(self.tasks * self.calls_per_task * self.tokens_per_call * self.runs)


def build_matrix(*, n_models_dev: int, n_models_test: int, harness_ablations: int) -> list[Cell]:
    """Default matrix aligned with docs/api_eval_protocol.md."""
    cells = [
        Cell("anchor dev (reference/structured)", "dev", 27, 4.0, 7_000, 1),
        Cell("anchor test (reference/structured)", "test", 9, 4.0, 7_000, 1),
        Cell(
            f"cross-model test (reference/structured) ×{max(0, n_models_test - 1)}",
            "test",
            9,
            4.0,
            7_000,
            max(0, n_models_test - 1),
        ),
        Cell("harness ablation minimal test", "test", 9, 1.5, 6_000, 1),
        Cell("harness ablation inline test", "test", 9, 3.5, 6_500, 1),
        Cell(
            f"harness ablation structured test (extra configs)",
            "test",
            9,
            4.0,
            7_000,
            max(0, harness_ablations - 2),
        ),
    ]
    if n_models_dev > 1:
        cells.append(
            Cell(
                f"optional extra dev ×{n_models_dev - 1}",
                "dev",
                27,
                4.0,
                7_000,
                n_models_dev - 1,
            )
        )
    return cells


def main() -> None:
    parser = argparse.ArgumentParser(description="RHB API eval token budget report")
    parser.add_argument("--models-dev", type=int, default=1, help="Models with full dev 27")
    parser.add_argument("--models-test", type=int, default=3, help="Models with test 9")
    parser.add_argument("--harness-ablations", type=int, default=3, help="Harness configs on test")
    parser.add_argument("--budget", type=int, default=100_000_000)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    cells = build_matrix(
        n_models_dev=args.models_dev,
        n_models_test=args.models_test,
        harness_ablations=args.harness_ablations,
    )
    total = sum(c.tokens for c in cells)
    rows = [
        {
            "name": c.name,
            "split": c.split,
            "tasks": c.tasks,
            "runs": c.runs,
            "calls_per_task": c.calls_per_task,
            "tokens_per_call": c.tokens_per_call,
            "tokens_est": c.tokens,
        }
        for c in cells
    ]

    if args.json:
        print(
            json.dumps(
                {
                    "total_tokens_est": total,
                    "budget": args.budget,
                    "usage_pct": round(total / args.budget * 100, 2),
                    "rows": rows,
                },
                indent=2,
            )
        )
        return

    print("RHB API Eval Token Budget (bidirectional, estimated)")
    print("=" * 72)
    print(f"{'Cell':<42} {'Runs':>4} {'Tokens':>12}")
    print("-" * 72)
    for c in cells:
        print(f"{c.name:<42} {c.runs:>4} {c.tokens:>12,}")
    print("-" * 72)
    print(f"{'TOTAL':<42} {'':>4} {total:>12,}")
    print(f"Budget (default nightly): {args.budget:,}  ({total / args.budget * 100:.1f}%)")
    print()
    print("Assumptions: reference/structured ~4 calls/task ~7K tok/call; minimal ~1.5 calls ~6K.")
    print("Add 20% buffer for retries/recovery. See docs/token_budget_report.md")


if __name__ == "__main__":
    main()

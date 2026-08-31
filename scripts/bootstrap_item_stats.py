#!/usr/bin/env python3
"""题目级经验难度 + bootstrap CI（替代数据量不足的 IRT）。

输入：一份或多份 results.json（每题一条观测时，CI 反映跨题通过率的不确定性；
若提供多次 run，则按 task_id 聚合多次观测）。
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def _load_results(paths: list[Path]) -> list[dict]:
    rows: list[dict] = []
    for p in paths:
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, list):
            rows.extend(data)
        else:
            raise ValueError(f"Expected list in {p}")
    return rows


def _bootstrap_mean(vals: list[float], *, B: int, seed: int) -> dict:
    if not vals:
        return {"mean": float("nan"), "ci95": [float("nan"), float("nan")], "n": 0}
    rng = random.Random(seed)
    n = len(vals)
    means = []
    for _ in range(B):
        sample = [vals[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lo = means[int(0.025 * B)]
    hi = means[min(B - 1, int(0.975 * B))]
    return {"mean": sum(vals) / n, "ci95": [lo, hi], "n": n, "B": B}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", nargs="+", required=True, help="results.json paths")
    parser.add_argument("--out", default="results/claims/item_difficulty_bootstrap.json")
    parser.add_argument("--threshold", type=float, default=0.6)
    parser.add_argument("--B", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    rows = _load_results([Path(p) for p in args.results])
    by_task: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_task[r["task_id"]].append(r)

    items = []
    pass_flags = []
    overalls = []
    for tid, group in sorted(by_task.items()):
        scores = [float(g["scores"]["overall"]) for g in group]
        passes = [1.0 if s >= args.threshold else 0.0 for s in scores]
        mean_overall = sum(scores) / len(scores)
        pass_rate = sum(passes) / len(passes)
        # 经验难度：1 - pass_rate（越高越难）
        items.append(
            {
                "task_id": tid,
                "n_obs": len(group),
                "mean_overall": round(mean_overall, 4),
                "pass_rate": round(pass_rate, 4),
                "empirical_difficulty": round(1.0 - pass_rate, 4),
                "capability": group[0].get("capability_tag")
                or (group[0].get("scores", {}).get("details") or {}).get("capability"),
            }
        )
        pass_flags.extend(passes)
        overalls.extend(scores)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "method": "empirical_pass_rate_plus_bootstrap_ci",
        "irt_skipped_reason": (
            "IRT requires many examinees per item; current data typically has 1 observation "
            "per item (e.g. single GLM-5.2 run). We report bootstrap CI on mean overall / "
            "pass rate instead."
        ),
        "threshold": args.threshold,
        "global_overall": _bootstrap_mean(overalls, B=args.B, seed=args.seed),
        "global_pass_rate": _bootstrap_mean(pass_flags, B=args.B, seed=args.seed + 1),
        "items": items,
        "sources": args.results,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out} | items={len(items)} | global_pass={payload['global_pass_rate']}")


if __name__ == "__main__":
    main()

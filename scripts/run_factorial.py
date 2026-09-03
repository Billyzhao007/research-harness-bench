#!/usr/bin/env python3
"""Run or analyze factorial harness ablations (mock-safe analyze)."""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
from pathlib import Path


def _load_overall(path: Path) -> dict[str, float]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {r["task_id"]: float(r["scores"]["overall"]) for r in data}


def _bootstrap_ci(diffs: list[float], b: int = 1000, alpha: float = 0.05) -> tuple[float, float, float]:
    if not diffs:
        return float("nan"), float("nan"), float("nan")
    mean = sum(diffs) / len(diffs)
    rng = random.Random(42)
    means = []
    n = len(diffs)
    for _ in range(b):
        sample = [diffs[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lo = means[int(alpha / 2 * b)]
    hi = means[int((1 - alpha / 2) * b) - 1]
    return mean, lo, hi


def _model_prefix(run_name: str) -> str:
    for marker in ("_test_", "_dev_"):
        if marker in run_name:
            return run_name.split(marker)[0]
    return run_name


def _pick_pair(candidates: list[Path]) -> tuple[Path | None, Path | None]:
    by_kind: dict[str, dict[str, Path]] = {}
    for p in candidates:
        name = p.parent.name
        if name.startswith("smoke"):
            continue
        prefix = _model_prefix(name)
        if name.endswith("_test_ref_struct") or "_test_ref_struct" in name:
            by_kind.setdefault(prefix, {})["ref"] = p
        elif name.endswith("_test_min_inline") or "_test_min_" in name:
            by_kind.setdefault(prefix, {})["mini"] = p

    # Prefer anchor model with both ref_struct + min_inline
    for prefix in sorted(by_kind):
        pair = by_kind[prefix]
        if "ref" in pair and "mini" in pair:
            return pair["ref"], pair["mini"]

    ref = None
    mini = None
    for p in candidates:
        s = str(p)
        if "__minimal" in s and "test" in s:
            mini = mini or p
        elif "/test/" in s and "__minimal" not in s:
            ref = ref or p
    return ref, mini


def analyze(results_root: Path, out: Path) -> None:
    candidates = list(results_root.rglob("results.json"))
    ref, mini = _pick_pair(candidates)
    lines = ["# Factorial 分析结果", ""]
    if not ref or not mini:
        lines += [
            "未找到成对的 test/reference 与 test/minimal 结果。",
            "请先完成 Night 2 消融，或指定 --ref / --minimal。",
            "",
        ]
    else:
        a = _load_overall(ref)
        b = _load_overall(mini)
        common = sorted(set(a) & set(b))
        diffs = [a[t] - b[t] for t in common]
        mean, lo, hi = _bootstrap_ci(diffs)
        lines += [
            f"- reference: `{ref}`",
            f"- minimal: `{mini}`",
            f"- n paired tasks: {len(common)}",
            f"- mean(reference − minimal): {mean:.3f}",
            f"- bootstrap 95% CI: [{lo:.3f}, {hi:.3f}]",
            "",
            "注：n=9 时结论标为 preliminary。",
            "",
        ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out}")


def run_ablation(args: argparse.Namespace) -> None:
    env_prefix = "export PYTHONPATH=. RHB_TOKEN_ENFORCE=1 RHB_FAST=0; "
    cmds = [
        f"{env_prefix}python run_eval.py --split test --model {args.model} --harness reference "
        f"--evidence-store structured --data-dir {args.data_dir}",
        f"{env_prefix}python run_eval.py --split test --model {args.model} --harness minimal "
        f"--data-dir {args.data_dir}",
    ]
    if args.mock:
        cmds = [c + " --mock" for c in cmds]
    for c in cmds:
        print("RUN:", c)
        subprocess.check_call(c, shell=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--mock", action="store_true")
    parser.add_argument("--model", default="GLM-5.2")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--results-root", default="results")
    parser.add_argument("--out", default="docs/factorial_results.md")
    args = parser.parse_args()

    if args.run:
        run_ablation(args)
    analyze(Path(args.results_root), Path(args.out))


if __name__ == "__main__":
    main()

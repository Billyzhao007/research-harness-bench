#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from rhb.config import load_dotenv
from rhb.eval_lock import EvalLockError, acquire_lock, release_lock
from rhb.graders.llm_judge import llm_judge_grade
from rhb.graders.rule import grade_task
from rhb.harness.minimal import MinimalHarness
from rhb.harness.reference import ReferenceHarness
from rhb.harness.tracing import append_trace
from rhb.repro import collect_manifest, write_manifest
from rhb.tasks.loader import load_tasks
from rhb.tasks.schema import EvalResult, HarnessConfig
from rhb.token_budget import TokenBudgetExceeded, load_ledger

load_dotenv()


def _make_harness(name: str, config: HarnessConfig | None, mock: bool):
    if name == "minimal":
        return MinimalHarness(config=config, mock=mock)
    return ReferenceHarness(config=config, mock=mock)


def run_eval(
    *,
    data_path: Path,
    model: str,
    output_dir: Path,
    mock: bool = False,
    use_llm_judge: bool = False,
    harness_config: HarnessConfig | None = None,
    limit: int = 0,
    harness_name: str = "reference",
) -> list[EvalResult]:
    tasks = load_tasks(data_path)
    if limit > 0:
        tasks = tasks[:limit]
    harness = _make_harness(harness_name, harness_config, mock)
    output_dir.mkdir(parents=True, exist_ok=True)

    results: list[EvalResult] = []
    trace_file = output_dir / "traces.jsonl"
    if trace_file.exists():
        trace_file.unlink()

    for task in tasks:
        if os.getenv("RHB_TOKEN_ENFORCE", "1") == "1":
            ledger = load_ledger()
            if ledger.remaining < 10_000:
                raise TokenBudgetExceeded(
                    f"Stopping eval: only {ledger.remaining:,} tokens remaining in nightly budget"
                )
        trace = harness.run_task(task, model=model)
        append_trace(trace, trace_file)

        if use_llm_judge:
            scores = llm_judge_grade(task, trace, model=model)
            scores.overall = (
                task.rubric_weights.task_success * scores.task_success
                + task.rubric_weights.evidence_grounding * scores.evidence_grounding
                + task.rubric_weights.branch_utility * scores.branch_utility
                + task.rubric_weights.step_efficiency * scores.step_efficiency
                + task.rubric_weights.trace_completeness * scores.trace_completeness
            )
        else:
            scores = grade_task(task, trace)

        result = EvalResult(
            task_id=task.task_id,
            model=model,
            harness=harness.name,
            scores=scores,
            passed=scores.overall >= 0.6,
        )
        results.append(result)

    results_path = output_dir / "results.json"
    results_path.write_text(
        json.dumps([r.model_dump(mode="json") for r in results], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ResearchHarness-Bench evaluation")
    parser.add_argument("--split", default="dev", choices=["dev", "test"])
    parser.add_argument("--model", default="mock-model")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--output-dir", default="results")
    parser.add_argument("--mock", action="store_true", help="Use deterministic mock responses")
    parser.add_argument("--llm-judge", action="store_true", help="Blend scores with LLM judge")
    parser.add_argument(
        "--context-budget",
        type=int,
        default=8000,
        help="LLM max_tokens（输出上限）；与 evidence 截断无关",
    )
    parser.add_argument(
        "--evidence-char-limit",
        type=int,
        default=12000,
        help="structured evidence_store 注入 ACT 的字符上限（与 context-budget 正交）",
    )
    parser.add_argument(
        "--branch-policy", default="parallel", choices=["parallel", "sequential", "none"]
    )
    parser.add_argument("--evidence-store", default="inline", choices=["inline", "structured"])
    parser.add_argument(
        "--recovery", default="retry_once", choices=["none", "retry_once", "replan"]
    )
    parser.add_argument("--limit", type=int, default=0, help="Evaluate first N tasks only")
    parser.add_argument("--harness", default="reference", choices=["reference", "minimal"])
    parser.add_argument(
        "--run-id",
        default="",
        help="If set, write results to results/runs/{run_id}/ (flat, for matrix batches)",
    )
    parser.add_argument(
        "--no-lock", action="store_true", help="Allow concurrent eval (not recommended)"
    )
    args = parser.parse_args()

    if not args.mock and not args.no_lock:
        try:
            acquire_lock()
        except EvalLockError as exc:
            print(f"ERROR: {exc}")
            raise SystemExit(1) from exc

    try:
        _run_main(args)
    finally:
        if not args.mock and not args.no_lock:
            release_lock()


def _run_main(args: argparse.Namespace) -> None:
    data_path = Path(args.data_dir) / args.split / "tasks.jsonl"
    model_tag = args.model.replace("/", "_")
    harness_tag = args.harness if args.harness != "reference" else ""
    out_name = f"{model_tag}__{harness_tag}" if harness_tag else model_tag
    if args.run_id:
        output_dir = Path(args.output_dir) / "runs" / args.run_id
    else:
        output_dir = Path(args.output_dir) / args.split / out_name

    config = HarnessConfig(
        context_budget=args.context_budget,
        evidence_char_limit=args.evidence_char_limit,
        branch_policy=args.branch_policy,
        evidence_store=args.evidence_store,
        recovery=args.recovery,
    )

    if not args.mock:
        manifest = collect_manifest(
            split=args.split,
            model=args.model,
            harness=args.harness,
            harness_config=config.model_dump(),
            data_path=data_path,
            mock=args.mock,
        )
        write_manifest(manifest, output_dir)

    results = run_eval(
        data_path=data_path,
        model=args.model,
        output_dir=output_dir,
        mock=args.mock,
        use_llm_judge=args.llm_judge,
        harness_config=config,
        limit=args.limit,
        harness_name=args.harness,
    )

    avg = sum(r.scores.overall for r in results) / max(len(results), 1)
    ledger = load_ledger()
    print(f"Evaluated {len(results)} tasks | model={args.model} | overall={avg:.3f}")
    print(f"Token budget: {ledger.used:,}/{ledger.budget:,} used ({ledger.remaining:,} remaining)")
    print(f"Results written to {output_dir}")


if __name__ == "__main__":
    main()

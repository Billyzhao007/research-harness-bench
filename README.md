# ResearchHarness-Bench

**ResearchHarness-Bench (RHB)** measures how an agent *harness*, meaning the orchestration around the model rather than the model itself, affects pre-experiment research reasoning. It covers three capabilities and attributes differences to individual harness axes in a factorial design.

| Capability | Task |
|---|---|
| HypothesisFork | Branch into competing hypotheses and design ways to test them. |
| EvidenceMerge | Synthesize paper abstracts into a conclusion with structured citations. |
| ContradictionFind | Find conflicts across sources and propose a reconciliation. |

## Harness axes

| Axis | Options | Effect |
|---|---|---|
| `context_budget` | int | LLM `max_tokens` (output cap) |
| `evidence_char_limit` | int | character cap on injected structured evidence |
| `branch_policy` | `parallel` / `sequential` / `none` | hypothesis branching strategy |
| `evidence_store` | `inline` / `structured` | how evidence is stored and cited |
| `recovery` | `none` / `retry_once` / `replan` | recovery from malformed JSON |

An earlier version used `context_budget` both as `max_tokens` and as the evidence slice length. The two are now separate parameters ([docs/harness_axes.md](docs/harness_axes.md), [docs/factorial_protocol.md](docs/factorial_protocol.md)).

## Grading

The rule-based grader scores `task_success`, `evidence_grounding`, `branch_utility`, `step_efficiency` and `trace_completeness`.
- Evidence grounding counts structured citations only, never raw text.
- When a task's oracle lists no evidence IDs, that dimension is excluded and the remaining weights are renormalized. Without this, timeouts and empty answers could pass for free.

## Reproducible claims

| Claim | Command | Result |
|---|---|---|
| After the grader fix, 8 adversarial probes (empty answers, timeout fallbacks, and so on) get 0 free passes at threshold 0.6. The highest probe score is 0.475. | `uv run python scripts/adversarial_grader_probe.py` | [`results/claims/grader_adversarial.json`](results/claims/grader_adversarial.json) |
| Adversarial grader unit tests pass. | `uv run pytest tests/test_grader_adversarial.py` | pytest |
| The local dev gate passes with no API calls. | `bash scripts/dev_check.sh` | terminal |
| The leaderboard contains no mock-model rows. | `uv run python scripts/generate_leaderboard.py` | [`leaderboard.md`](leaderboard.md) |

## Results (preliminary)

- **Harness comparison** on 9 paired held-out test tasks with gpt-5.5: reference harness (structured evidence) minus minimal harness (inline evidence) = **+0.065** mean overall, bootstrap 95% CI **[−0.023, 0.173]**. The interval includes zero, and the two configurations differ on more than one axis. Details: [docs/factorial_results.md](docs/factorial_results.md).
- **Failure analysis.** The main failure mode is missing structured citations on contradiction tasks, even when the evidence store is structured ([docs/experiments_status.md](docs/experiments_status.md)).
- **Leaderboard** for the test split with the reference harness: [leaderboard.md](leaderboard.md).

Reported runs use the curated v2 set: 41 dev and 9 test tasks (`data/v2/`, from `data/v2/gold_50.jsonl`). `data/dev` and `data/test` hold the original generated set (27 and 9 tasks).

## Quick start

```bash
uv sync --group dev
bash scripts/dev_check.sh        # lint + tests, no API calls
```

### Data (no LLM calls)

```bash
uv run python scripts/generate_data.py
uv run python scripts/curate_arxiv.py --output data/v2/gold_50.jsonl --also-split   # --no-arxiv for fully offline
```

Protocol: [docs/data_curation_protocol.md](docs/data_curation_protocol.md).

### Real evaluation (the only step that calls an API)

```bash
cp .env.example .env              # add keys locally; never commit .env
set -a && source .env && set +a
export PYTHONPATH=. RHB_TOKEN_ENFORCE=1 RHB_FAST=0

uv run python run_eval.py --split test --model GLM-5.2 --evidence-store structured
bash scripts/run_night1.sh        # dev + test for one model
bash scripts/run_night2.sh        # second model + minimal vs. reference ablation
uv run python scripts/watch_progress.py --web   # progress at http://127.0.0.1:8765
```

`run_baseline.py` runs in mock mode by default and needs `--real` for API calls. Every run goes through a token ledger ([docs/token_budget_report.md](docs/token_budget_report.md)).

### Human validation

A blind annotation pack of 60 items is prepared (`data/human_eval/`, [docs/human_eval/](docs/human_eval/)). **No human labels have been collected yet**, so no grader–human agreement is reported.

```bash
uv run python scripts/prepare_human_eval.py
uv run python scripts/calibrate_grader.py     # after labels are filled in
```

## Documents

- [docs/TASK_SPEC.md](docs/TASK_SPEC.md): task format
- [docs/grader_adversarial.md](docs/grader_adversarial.md): grader hardening
- [docs/related_work.md](docs/related_work.md)
- [paper/draft.md](paper/draft.md): working draft, not published
- [contrib/pawbench/](contrib/pawbench/): proposed 12-task slice for PawBench, not submitted

## License

[MIT](LICENSE)

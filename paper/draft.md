# ResearchHarness-Bench: Factorial Evaluation of Agent Harnesses on Scientific Reasoning Chains

**Draft** — ICML-oriented working paper. Numbers marked `TODO` await Night1/2 reruns under the fixed grader.

## Abstract

Existing agent benchmarks emphasize tool use, coding, or end-to-end scientific workflows, but provide limited attribution for how *orchestration harnesses* shape pre-experiment research cognition. We introduce **ResearchHarness-Bench (RHB)**, a factorial benchmark over three capabilities—**HypothesisFork**, **EvidenceMerge**, and **ContradictionFind**—and four harness axes (`context_budget`, `branch_policy`, `evidence_store`, `recovery`). We harden a rule-based grader against free-pass failures (e.g., timeout fallbacks scoring pass when oracle evidence requirements are absent) by **excluding inapplicable rubric dimensions and renormalizing weights**. We release tasks, protocols, a token ledger, and adversarial probes. **TODO:** insert Night1/2 model×harness results, human–grader Spearman ρ, and failure taxonomy counts after live API runs and annotation.

## 1. Introduction

Research agents increasingly draft hypotheses, synthesize literature, and reconcile contradictions before any experiment is run. Harness choices—branch exploration, structured evidence stores, recovery policies, and output token budgets—can dominate outcomes, yet most leaderboards collapse these choices into a single model ranking.

**Gap.** Tool-use harnesses (e.g., PawBench / Harness-Bench) and executable suites (SWE-bench) do not isolate scientific *reasoning-chain* behaviors under controlled orchestration. Science-oriented agents (ScienceAgentBench, PaperBench, MLAgentBench) target workflows that are hard to factorialize.

**Contributions.**

1. A capability-tagged task suite for research cognition with an auditable oracle and rubric.
2. A four-axis factorial protocol with explicit decoupling of `context_budget` (LLM `max_tokens`) from evidence injection limits.
3. A grader hardening result: inapplicable dimensions must be dropped and weights renormalized—otherwise timeout/empty fallbacks can pass.
4. Open evaluation tooling: token budget ledger, adversarial probes, human calibration pack, bootstrap item statistics (IRT deferred; see Limitations).

## 2. Related Work

We position RHB as complementary to harness robustness benchmarks and scientific workflow agents. Detailed mapping appears in `docs/related_work.md`. In short: RHB reuses the “measure the harness, not only the model” philosophy, but switches the domain to evidence-grounded scientific reasoning with factorial attribution to `branch_policy` / `evidence_store` / etc.

## 3. Benchmark Design

### 3.1 Task taxonomy

| Capability | Goal | Typical oracle |
|---|---|---|
| HypothesisFork | Distinct mechanisms + validation steps | keywords, validation steps |
| EvidenceMerge | Synthesize abstracts with citations | `evidence_ids`, conclusion |
| ContradictionFind | Locate conflicts + reconciliation | contradiction points |

### 3.2 Oracle and rubric

Primary metrics: `task_success`, `evidence_grounding`, `branch_utility`, `step_efficiency`, `trace_completeness`. Evidence grounding counts structured citations only (no raw-text leakage). When the oracle lists no `evidence_ids`, **evidence_grounding is excluded from the weighted overall and remaining weights are renormalized** (fix for HF-E04-style free passes).

### 3.3 Harness axes

- `context_budget`: completion `max_tokens` (not evidence char truncation).
- `evidence_char_limit`: independent cap for structured store injection.
- `branch_policy`: `parallel` | `sequential` | `none`.
- `evidence_store`: `inline` | `structured`.
- `recovery`: `none` | `retry_once` | `replan`.

See `docs/harness_axes.md`.

### 3.4 Data

Template tasks plus curated arXiv-style gold subsets (`data/v2/gold_50`). LLM enhancement of abstracts must coerce dict-shaped abstracts to strings (`rhb/synth/llm_enhance.py`).

## 4. Experimental Protocol

Frozen factorial protocol: `docs/factorial_protocol.md`. Token enforcement via ledger; eval lock prevents concurrent runs. Human calibration: 60-item pack (`data/human_eval/`), protocol in `docs/human_eval/protocol.md`.

**Reproduce claims**

```bash
uv run python scripts/adversarial_grader_probe.py
uv run pytest tests/test_grader_adversarial.py
uv run python scripts/bootstrap_item_stats.py --results results/test/GLM-5.2/results.json
```

Night1/2 (API):

```bash
bash scripts/run_night1.sh
bash scripts/run_night2.sh
```

## 5. Results

### 5.1 Grader adversarial analysis

Adversarial probes (empty answer, timeout fallback, keyword dump, empty shell fields) are reported in `results/claims/grader_adversarial.json`. **TODO:** paste table of overall scores after local probe run in this draft’s companion claim file. Design target: **zero free passes at threshold 0.6**.

### 5.2 Model × harness (Fig3 heatmap)

**TODO:** fill after Night1/2 under the fixed grader. Do not cite pre-fix GLM overall numbers as final—historical `results/test/GLM-5.2` used the vulnerable rubric.

### 5.3 Ablation: minimal vs reference

**TODO:** paired bootstrap CI from `scripts/run_factorial.py --analyze-only` after Night2.

### 5.4 Failure taxonomy (Fig4)

**TODO:** mine traces with `scripts/analyze_failures.py` for timeout, empty citation, paraphrase branches, JSON recovery loops.

## 6. Analysis and Discussion

### 6.1 When harnesses help

**TODO:** stratified by capability—structured store expected to lift EvidenceMerge grounding; branching expected to lift HypothesisFork utility.

### 6.2 Grader validity

Human labels in `pack_60` start as null; fill outputs via `scripts/fill_human_eval_outputs.py`, annotate per `docs/human_eval/ANNOTATION_STEPS.md`, then `scripts/calibrate_grader.py` for Spearman ρ. **TODO:** ρ values.

### 6.3 Limitations

- Synthetic / template tasks; migration to fully human-verified gold ongoing.
- Sample sizes (dev 27 / test 9) are small; report CIs, avoid overclaiming.
- **IRT not estimated:** typically one observation per item; we use empirical pass rates + bootstrap CI (`scripts/bootstrap_item_stats.py`) instead.
- API Night runs depend on provider quota; incomplete nights must not invent numbers.

## 7. Conclusion

RHB provides a factorial lens on research-cognition harnesses and a concrete grading lesson: unused oracle requirements must not donate free weight. We release code, protocols, and adversarial probes so every reported claim is one command away from reproduction.

## References

See `docs/related_work.md` for bibliography stubs.

## Appendix A — Reproducibility

Environment: Python ≥3.11, `uv sync --group dev`. Secrets via `.env` (never committed). CI: lint / test / smoke-repro workflows from the shared template.

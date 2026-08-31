# Task Specification

## Schema

Each task is a JSON object (one per line in `tasks.jsonl`):

| Field | Type | Description |
|-------|------|-------------|
| `task_id` | string | Unique id, e.g. `EM-M02` |
| `capability_tag` | enum | `HypothesisFork` / `EvidenceMerge` / `ContradictionFind` |
| `difficulty` | enum | `easy` / `medium` / `hard` |
| `variant` | int | 1–4, variant 4 held out for test |
| `human_verified` | bool | Spot-checked by human |
| `input` | object | `background`, `abstracts[]`, `question`, `constraints[]` |
| `oracle` | object | Ground-truth grading keys |
| `rubric_weights` | object | Per-metric weights (sum to 1.0) |
| `metadata` | object | Domain, method, enhance status |

## Capabilities

### HypothesisFork

**Goal:** Generate 2–3 falsifiable hypotheses and validation steps.

**Required output fields:** `hypotheses`, `validation_steps`, `rationale`

**Grading emphasis:** field completeness, keyword coverage, branch utility

### EvidenceMerge

**Goal:** Synthesize conclusion from multiple abstracts with explicit citations.

**Required output fields:** `conclusion`, `supporting_evidence`, `opposing_evidence`, `open_questions`

**Grading emphasis:** evidence grounding (cited ids must exist in input)

### ContradictionFind

**Goal:** Locate cross-abstract contradictions, explain causes, propose reconciliation experiments.

**Required output fields:** `contradictions`, `causes`, `reconciliation_experiments`

**Grading emphasis:** contradiction keyword hit + evidence grounding

## Harness Phases

| Phase | Purpose |
|-------|---------|
| `plan` | Decompose task, outline evidence and branches |
| `retrieve` | Build structured evidence store (when `evidence_store=structured`) |
| `branch` | Parallel hypothesis exploration (HypothesisFork + `branch_policy=parallel`) |
| `act` | Produce final JSON answer |
| `recover` | Fix malformed JSON (`recovery=retry_once`) |
| `verify` | Cross-check contradictions cite evidence (ContradictionFind) |

## Metrics

| Metric | Definition |
|--------|------------|
| Task Success | Oracle field/keyword/conclusion hit rate |
| Evidence Grounding | Fraction of oracle evidence ids cited |
| Branch Utility | Uniqueness of branches/hypotheses |
| Step Efficiency | `difficulty_budget / steps_used` |
| Trace Completeness | Steps with non-empty rationale |

Pass threshold: `overall >= 0.6`

## Splits

- **dev:** 27 tasks (variants 1–3)
- **test:** 9 tasks (variant 4 per capability×difficulty)

## Data Provenance

- `template`: rule-based generator (`rhb/synth/generate.py`)
- `llm_enhanced`: LLM-enriched abstracts (`scripts/enhance_abstracts.py`)
- `human_verified`: spot-checked subset (variant=1)

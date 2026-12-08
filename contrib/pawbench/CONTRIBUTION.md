# PawBench Contribution Proposal

## Summary

We propose adding a **research cognition task slice** (12 tasks) to PawBench, sourced from [ResearchHarness-Bench](https://github.com/Billyzhao007/research-harness-bench).

These tasks evaluate agent harness behavior on:

1. hypothesis forking and validation design
2. evidence synthesis with explicit citation grounding
3. contradiction detection across literature branches

## Motivation

Current PawBench tasks emphasize tool-use and general agent completion. Research workflows require additional harness capabilities:

- maintaining evidence chains across branches
- structured scientific reasoning outputs
- recovery from malformed JSON / missing fields

RHB provides reproducible synthetic tasks with oracle graders for these capabilities.

## Proposed Tasks

See `tasks_slice.jsonl` in this directory.

Each task includes:

- `task_id`
- `capability_tag`
- `difficulty`
- `input` (background, abstracts, question)
- `oracle` (required fields, evidence ids, contradiction points)
- `rubric_weights`

## Grader

We recommend a hybrid grader:

- **Rule-based** (primary): field presence, evidence id grounding, contradiction keyword hit
- **LLM-judge** (optional): semantic quality blend

Reference implementation: `rhb/graders/rule.py` in ResearchHarness-Bench.

## Minimal Repro Command

```bash
git clone https://github.com/Billyzhao007/research-harness-bench.git
cd ResearchHarness-Bench
pip install -r requirements.txt
python scripts/generate_data.py
python run_eval.py --split dev --mock --model mock-gpt-4o-mini
```

## Issue Template (for PawBench)

```markdown
### Proposal: Research Cognition Task Slice (12 tasks)

**Source:** ResearchHarness-Bench contrib/pawbench

**Task types:**
- research-planning (HypothesisFork)
- literature-synthesis (EvidenceMerge)
- consistency-audit (ContradictionFind)

**Grader:** rule-based with optional LLM-judge blend

**Ask:** feedback on task schema mapping before opening PR.
```

## Schema Mapping (draft)

| RHB field | PawBench field (proposed) |
|---|---|
| `task_id` | `id` |
| `input.question` | `prompt` |
| `input.abstracts` | `context.documents` |
| `oracle.required_fields` | `grader.required_keys` |
| `capability_tag` | `tags[]` |

## Contact

Open to iterate on schema with PawBench maintainers before submitting the formal PR.

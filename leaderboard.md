# ResearchHarness-Bench Leaderboard

> Auto-generated at 2026-08-31 14:33 UTC | split=`test` | harness=`reference`

| Rank | Model | Tasks | Overall | Task Success | Evidence | Branch | Efficiency | Trace |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | GLM-5.2 | 9 | 0.569 | 0.634 | 0.000 | 0.547 | 1.000 | 1.000 |

## Notes

- Mock / placeholder models are **excluded** (假数字原则：要么做真要么删掉).
- Regenerate after live runs: `uv run python scripts/generate_leaderboard.py`.
- Prefer `test` split for reported numbers; `dev` is for iteration.
- GLM-5.2 row below was **regraded** from historical traces with the fixed grader (`scripts/regrade_from_traces.py`); Evidence column may read ~0 for HF-heavy aggregates because inapplicable evidence dimensions are scored 0 after exclusion—inspect per-task `details.evidence_applicable`.
- Full Night1/2 factorial still TODO; see `docs/experiments_status.md`.

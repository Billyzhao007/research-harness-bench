# ResearchHarness-Bench Leaderboard

> Auto-generated at 2026-09-03 05:34 UTC | split=`test` | harness=`reference`

| Rank | Model | Tasks | Overall | Task Success | Evidence | Branch | Efficiency | Trace |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | gpt-5.5 | 9 | 0.765 | 0.770 | 0.333 | 0.629 | 1.000 | 1.000 |
| 2 | gpt-5.6-terra | 9 | 0.728 | 0.785 | 0.222 | 0.633 | 1.000 | 1.000 |
| 3 | gpt-5.6-sol | 9 | 0.693 | 0.798 | 0.111 | 0.628 | 1.000 | 1.000 |

## Notes

- Mock / placeholder models are **excluded** (假数字原则：要么做真要么删掉).
- Regenerate after live runs: `uv run python scripts/generate_leaderboard.py`.
- Prefer `test` split for reported numbers; `dev` is for iteration.

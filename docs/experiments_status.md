# 实验执行状态

## 本地已完成（无/弱 API）

| 项 | 命令 | 产物 |
|---|---|---|
| Grader 对抗探测 | `uv run python scripts/adversarial_grader_probe.py` | `results/claims/grader_adversarial.json`（free_passes=0） |
| 全量 pytest | `uv run pytest` | 35 passed |
| 历史 traces 重打分 | `uv run python scripts/regrade_from_traces.py --traces results/test/GLM-5.2/traces.jsonl --out-dir results/test/GLM-5.2` | `results/claims/regrade_GLM-5.2.json`；pass_rate 约 0.11 |
| Leaderboard 去 mock + 重算 | `uv run python scripts/generate_leaderboard.py` | `leaderboard.md` |
| Human pack 填输出 | `uv run python scripts/fill_human_eval_outputs.py` | `data/human_eval/pack_60_filled.jsonl`（60/60）；labels 待人工 |
| Bootstrap 题目统计 | `uv run python scripts/bootstrap_item_stats.py --results results/test/GLM-5.2/results.json` | `results/claims/item_difficulty_bootstrap.json` |

## 小规模真 API（已执行）

```bash
RHB_TOKEN_ENFORCE=0 RHB_FAST=1 \
uv run python run_eval.py --split test --model GLM-5.2 --limit 1 \
  --evidence-store inline --no-lock --output-dir results/claims_runs
```

- 状态：`results/claims/live_smoke_status.json` → `reason=ok`，1 题 overall≈0.86
- 端点：`.env` 中 `OPENAI_BASE_URL`（OpenAI 兼容）；环境另有 `ZHIPUAI_API_KEY`

## Night1 / Night2（全量 factorial，本轮未跑完）

**未执行原因**：密钥可用且 1 题烟测成功，但全量约 250 次 API、耗时长/成本高，本会话未自动跑满。勿把未跑结果写成数字。

复现：

```bash
export PYTHONPATH=.
export RHB_TOKEN_ENFORCE=1
export RHB_FAST=0
bash scripts/run_night1.sh   # enhance≤12 + GLM-5.2 dev/test
bash scripts/run_night2.sh   # 第二模型 + minimal vs reference
uv run python scripts/run_factorial.py --analyze-only --results-root results
uv run python scripts/generate_leaderboard.py
```

跑完后用**修复后** grader 的结果更新 `paper/draft.md` 中 TODO，并刷新 Fig3/Fig4。

# 实验执行状态

> 最后更新：2026-09-03（ikuncode 全量 eval matrix 完成）

## 本地已完成（无/弱 API）

| 项 | 命令 | 产物 |
|---|---|---|
| Grader 对抗探测 | `uv run python scripts/adversarial_grader_probe.py` | `results/claims/grader_adversarial.json`（free_passes=0） |
| 全量 pytest | `uv run pytest` | 35 passed |
| 一键门禁 | `bash scripts/dev_check.sh` | 零 API 全绿 |
| Human pack 填输出 | `uv run python scripts/fill_human_eval_outputs.py` | `data/human_eval/pack_60_filled.jsonl`（60/60）；**labels 待人工** |
| Bootstrap 题目统计 | `uv run python scripts/bootstrap_item_stats.py` | `results/claims/item_difficulty_bootstrap.json` |

## 全量 API Eval Matrix（2026-09-03 完成）

**入口：** `bash scripts/run_eval_matrix.sh`  
**Provider：** `https://api.ikuncode.cc/v1`（ikuncode）  
**Git commit：** `d6db0e0`  
**总 token：** 1,458,569（ledger）/ 1,420,707（runs 汇总）  
**日志：** `results/matrix_run.log`

### Phase A — Anchor dev + test（reference / structured）

| run_id | split | tasks | overall |
|---|---|---:|---:|
| `gpt-5.5_dev_ref_struct` | dev | 41 | 0.721 |
| `gpt-5.5_test_ref_struct` | test | 9 | 0.765 |

> 注：`data/v2/dev` 实际 41 题（含 arXiv gold 扩展），非协议初稿的 27 题。

### Phase B — Harness 消融（anchor gpt-5.5, test）

| run_id | harness | store | overall |
|---|---|---|---:|
| `gpt-5.5_test_ref_struct` | reference | structured | 0.765 |
| `gpt-5.5_test_ref_inline` | reference | inline | 0.660 |
| `gpt-5.5_test_min_inline` | minimal | inline | 0.700 |

**配对分析（reference/structured − minimal/inline）：** mean Δ = **+0.065**，bootstrap 95% CI **[−0.023, 0.173]**（n=9，preliminary）。见 `docs/factorial_results.md`。

### Phase C — 跨模型横评（test, reference / structured）

| Rank | Model | overall | task_success | evidence | branch |
|---:|---|---:|---:|---:|---:|
| 1 | gpt-5.5 | 0.765 | 0.770 | 0.333 | 0.629 |
| 2 | gpt-5.6-terra | 0.728 | 0.785 | 0.222 | 0.633 |
| 3 | gpt-5.6-sol | 0.693 | 0.798 | 0.111 | 0.628 |

Leaderboard：`leaderboard.md`（自动生成，排除 mock/smoke）。

### 失败分类（test, gpt-5.5 reference/structured）

见 `docs/analysis/failure_taxonomy.md`：

- `pass_ok`: 6/9
- `weak_grounding`: 3/9（均为 ContradictionFind：CF-E04/M04/H04）
- evidence_grounding 整体偏低（0.333），structured store 未完全解决 citation 问题

### 产物路径

```
results/runs/{run_id}/results.json
results/runs/{run_id}/traces.jsonl
results/runs/{run_id}/run_manifest.json
results/usage_report.json
results/token_ledger.json
```

## 待完成

| 项 | 状态 | 说明 |
|---|---|---|
| 人类 60 样本标注 | pending | `data/human_eval/pack_60_filled.jsonl` labels 待填 |
| Grader 校准 Spearman ρ | pending | 依赖人类标注 |
| `paper/draft.md` 数字填入 | partial | §5.2–5.4 已可引用 matrix 数字；ρ 仍 TODO |
| Git commit 文档/脚本修复 | optional | 不含 `.env`、`results/runs/` |

## 复现

```bash
export PYTHONPATH=.
set -a && source .env && set +a
bash scripts/run_eval_matrix.sh

# 离线分析（零 API）
python scripts/run_factorial.py --analyze-only --results-root results/runs
python scripts/generate_leaderboard.py
python scripts/usage_report.py --out results/usage_report.json
python scripts/analyze_failures.py \
  --traces results/runs/gpt-5.5_test_ref_struct/traces.jsonl \
  --tasks data/v2 --out docs/analysis/failure_taxonomy.md
```

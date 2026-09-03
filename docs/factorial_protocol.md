# Factorial 实验协议（冻结版）

## 设计

主效应轴（固定其他轴默认值；完整表见 Night 产物）：

| 轴 | 水平 A | 水平 B | 备注 |
|----|--------|--------|------|
| `branch_policy` | `none` / `parallel` | （Night2：reference parallel vs sequential 可选） | |
| `evidence_store` | `inline` | `structured` | |
| `harness` | `minimal` | `reference` | |
| `context_budget` | 固定默认 8000 | 敏感性：2k/4k/8k | **= max_tokens**；扫此轴时固定 evidence |
| `evidence_char_limit` | 固定默认 12000 | 可选敏感性 | 与 `context_budget` **解耦**；勿再共用同一参数截断 evidence JSON |

详见 [harness_axes.md](harness_axes.md)。

主对比（Night 2 必做）：

1. **Harness 主效应**：`minimal` vs `reference`（test 9 题，同模型）
2. **Evidence store**：`inline` vs `structured`（若 token 余量允许）

## 固定因素

- **Anchor 模型**：`RHB_ANCHOR_MODEL` — dev 27 + test 9 + harness 消融
- **横评模型**：`RHB_EVAL_MODELS` — 各 test 9（reference/structured）
- Split：消融与横评用 **test**（9）；画像用 **dev**（27，仅 anchor）
- `RHB_FAST=0`；`temperature=0.2`；`context_budget=8000`；`evidence_char_limit=12000`
- 详见 [api_eval_protocol.md](api_eval_protocol.md)

## 分析

```bash
python scripts/run_factorial.py --analyze-only --results-root results
```

- 逐任务配对差值（reference − minimal）
- bootstrap 95% CI（B=1000）；n=9 时标注 **preliminary**
- 按 capability 分层报告

## 禁止

- 同一窗口并行两个 `run_eval`
- 用 `context_budget` 去截断 evidence 字符串（已修复；见 harness_axes）
- 把 mock 模型写入对外 leaderboard
- 在 9/2 09:00 后追加 paratera 调用（本计划内历史约束；新仓以额度与文档为准）

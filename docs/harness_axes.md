# Harness 轴解耦说明

## 问题（red-team R5）

旧实现把 `context_budget` 同时用于：

1. 语义上的「上下文 token 预算」
2. structured `evidence_store` JSON 注入 ACT 时的**字符切片**（`blob[:context_budget]`）

这与 `evidence_store` 轴共变，factorial 归因不干净。

## 修复后契约

| 字段 | 含义 | Factorial 建议 |
|------|------|----------------|
| `context_budget` | 传给 LLM 的 `max_tokens` | 扫 {2k, 4k, 8k} 时固定 `evidence_store` |
| `evidence_char_limit` | structured evidence 注入字符上限 | 扫 evidence 轴时固定 `context_budget` |
| `evidence_store` | `inline` vs `structured` 流程 | 与上正交 |
| `branch_policy` | parallel / sequential / none | 独立 |
| `recovery` | none / retry_once / replan | 独立 |

CLI：

```bash
uv run python run_eval.py --context-budget 4000 --evidence-char-limit 12000 --evidence-store structured
```

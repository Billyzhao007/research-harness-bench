# 人类标注步骤（待用户完成）

## 已自动完成

- 输出包：`data/human_eval/pack_60_filled.jsonl`（60/60 条已填 `model_output`）
- 来自真实 traces：11
- 来自 mock harness 占位：49
- 仍缺失输出：0

## 需人工完成

1. 复制 `data/human_eval/pack_60_filled.jsonl` → `data/human_eval/labels.jsonl`（或就地编辑）。
2. **盲评**：不要打开 `oracle`、不要看 `results/*/results.json` 的 rule 分数。
3. 对每条将 `labels.task_success` / `evidence_grounding` / `branch_utility`
   填为离散档 `{0.0, 0.25, 0.5, 0.75, 1.0}`；`notes` 可写简短理由。
4. 建议 ≥2 名标注员；先 10 题校准；|Δ|>0.25 仲裁（见 `protocol.md`）。
5. 标注完成后运行：

```bash
uv run python scripts/calibrate_grader.py \
  --human data/human_eval/labels.jsonl \
  --auto-dir results \
  --out docs/human_eval/calibration_report.md
uv run python scripts/bootstrap_item_stats.py \
  --results results/test/GLM-5.2/results.json \
  --out results/claims/item_difficulty_bootstrap.json
```

## 为何不用 IRT

每题目前通常只有 1 次模型观测；IRT 需要每题大量不同被试响应。
降级为 **bootstrap CI + 经验通过率**，并在论文 limitations 中说明。

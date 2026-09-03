# 人类标注步骤

> 由 `scripts/prepare_human_eval.py` 自动生成/更新。零 API。

## 已自动完成

运行：

```bash
python scripts/prepare_human_eval.py
```

产物：

| 文件 | 用途 |
|------|------|
| `data/human_eval/pack_60_filled.jsonl` | 含 `model_output` + `output_source`（内部用） |
| `data/human_eval/labels_template.jsonl` | **标注员 JSON**（无 grader 分数、无 output_source） |
| `docs/human_eval/annotation_sheet.md` | 可读工作表（盲评友好） |

模型输出来自 eval matrix traces（`results/runs/gpt-5.5_*` 等），优先真实 API 结果。

## 需人工完成

1. 复制模板：`cp data/human_eval/labels_template.jsonl data/human_eval/labels.jsonl`
2. **盲评**：不要打开 task oracle；不要查看 `results/runs/*/results.json` 的 rule 分数。
3. 在 `labels.jsonl` 中为每条填写：
   - `labels.task_success` / `evidence_grounding` / `branch_utility`
   - 离散档：`{0.0, 0.25, 0.5, 0.75, 1.0}`
   - `labels.notes` 可选简短理由
4. 建议 ≥2 名标注员；先标 10 题校准；|Δ|>0.25 仲裁（见 [protocol.md](protocol.md)）。
5. 标注完成后：

```bash
python scripts/calibrate_grader.py \
  --human data/human_eval/labels.jsonl \
  --results-root results/runs \
  --out docs/human_eval/calibration_report.md
```

## 评分参考（摘要）

| 维度 | 1.0 | 0.0 |
|------|-----|-----|
| task_success | 满足题型 JSON schema + 核心问题回答完整 | 空输出 / 严重偏题 / 不可 parse |
| evidence_grounding | 正确引用 `[ID]` 且结论有证据支撑 | 无引用、幻觉引用、与摘要矛盾 |
| branch_utility | 假设/分支可区分且验证步骤可执行 | 重复分支、无验证步骤 |

完整定义见 [protocol.md](protocol.md)。

## 为何不用 IRT

每题目前通常只有 1 次模型观测；IRT 需要每题大量不同被试响应。
降级为 **bootstrap CI + 经验通过率 + Spearman ρ**，并在论文 limitations 中说明。

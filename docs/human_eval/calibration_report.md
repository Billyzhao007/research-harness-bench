# Grader 校准报告

- 人类标注条数：0
- 已填 task_success 标签：0
- 可配对条数（有标签且有 auto 分）：0
- auto 分数索引：50 tasks from `results/runs` (+ legacy `results`)

## 状态

尚无完整人类标签。请按 [ANNOTATION_STEPS.md](ANNOTATION_STEPS.md) 完成标注后重跑本脚本。

1. `python scripts/prepare_human_eval.py` 生成 `labels_template.jsonl`
2. 复制为 `data/human_eval/labels.jsonl` 并填写 labels
3. 重跑本脚本

占位结论：rule grader 已完成对抗硬化（evidence 不读 raw、HF diversity、schema）；
正式 ρ / κ 待 60 样本标注后填入。

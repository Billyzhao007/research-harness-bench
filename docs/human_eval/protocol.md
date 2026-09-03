# 人类评测协议（60 样本）

## 目标

校准 rule grader 与人类判断的一致性（Spearman / Cohen's κ），支撑 ICML 投稿的 validity 章节。

## 样本构成（n=60）

| 来源 | 数量 | 说明 |
|------|------|------|
| Template HF / EM / CF | 36 | 全量模板，每能力 12 |
| ARX 策展 EM/CF | 14 | `data/v2/gold_50` 中 arxiv 源 |
| 困难复本 / 边界 | 10 | 从 traces 中抽 HF 低分、空 citation、矛盾漏检 |

抽样脚本：`python scripts/sample_human_eval.py --out data/human_eval/pack_60.jsonl`

## 标注界面（离线 JSON）

每条样本字段：

```json
{
  "sample_id": "HE-001",
  "task_id": "EM-E01",
  "model_output": "...",
  "labels": {
    "task_success": 0.0,
    "evidence_grounding": 0.0,
    "branch_utility": 0.0,
    "notes": ""
  }
}
```

评分尺度：0.0 / 0.25 / 0.5 / 0.75 / 1.0（强制离散）。

## 标注员要求

- ≥2 名标注员；先 10 题校准（共识会议）
- 分歧 |Δ| > 0.25 进入仲裁
- 禁止查看 `oracle` 与 rule grader 分数（盲评）

## 校准报告产出

运行：

```bash
python scripts/calibrate_grader.py \
  --human data/human_eval/labels.jsonl \
  --results-root results/runs \
  --out docs/human_eval/calibration_report.md
```

标注准备（零 API）：

```bash
python scripts/prepare_human_eval.py
# → labels_template.jsonl, annotation_sheet.md
```

报告须含：各指标 Spearman ρ、散点摘要、系统性偏差（rule 偏高/偏低）、是否需调权。

## 状态

- [x] 协议文档
- [x] 抽样脚本 + 60 样本包骨架
- [x] matrix traces 填充 model_output（`prepare_human_eval.py`）
- [ ] 人类标注完成（复制 `labels_template.jsonl` → `labels.jsonl`）
- [ ] 最终校准报告数字（依赖标注）

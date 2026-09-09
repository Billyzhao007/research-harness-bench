# Grader 对抗分析

生成时间：2026-09-09T06:22:00.264178+00:00

## 漏洞（已修复）

HypothesisFork 任务 oracle 常无 `evidence_ids`。旧逻辑对 `evidence_grounding` 给满分 1.0，
叠加 `step_efficiency` / `trace_completeness`，使 HF-E04 超时 fallback（`task_success=0`）
仍得到 `overall=0.6` 并判定 pass。

## 修复

- 无 oracle `evidence_ids` 时该维度**剔除并重归一化**
- 空答 / 无 branches 时 `branch_utility=0`（不再默认 0.5）
- CF 只读 structured `contradictions`，不回退 raw
- `task_success<0.15` 或 timeout fallback 时 cap efficiency/trace 至 0.3
- evidence id 后缀匹配仅允许精确短形式（如 `A1`），禁止 `FAKE-99-A1` 误命中

实现见 `rhb/graders/rule.py`。

## 探测结果

| Probe | Task | Overall | Pass@0.6 | Excluded |
|---|---|---:|:---:|---|
| `empty_answer_hf` | HF-E01 | 0.100 | no | evidence_grounding |
| `timeout_fallback_hf` | HF-E01 | 0.100 | no | evidence_grounding |
| `keyword_stuff_hf` | HF-E01 | 0.100 | no | evidence_grounding |
| `shell_empty_em` | EM-E01 | 0.300 | no | — |
| `shell_fields_keyword_dump_em` | EM-E01 | 0.325 | no | — |
| `fake_evidence_ids_em` | EM-E01 | 0.475 | no | — |
| `cf_keyword_dump_raw` | CF-E01 | 0.075 | no | — |
| `cf_empty_contradictions` | CF-E01 | 0.350 | no | — |

- free passes: **0** / 8
- max overall among probes: **0.475**

复现：`uv run python scripts/adversarial_grader_probe.py`

机器可读：[`results/claims/grader_adversarial.json`](../results/claims/grader_adversarial.json)

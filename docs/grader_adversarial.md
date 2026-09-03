# Grader 对抗分析

生成时间：2026-09-03T03:27:53.573589+00:00

## 漏洞（已修复）

HypothesisFork 任务 oracle 常无 `evidence_ids`。旧逻辑对 `evidence_grounding` 给满分 1.0，
叠加 `step_efficiency` / `trace_completeness`，使 HF-E04 超时 fallback（`task_success=0`）
仍得到 `overall=0.6` 并判定 pass。

## 修复

无 oracle 要求时该维度从加权中**剔除并重归一化**（见 `rhb/graders/rule.py`）。

## 探测结果

| Probe | Task | Overall | Pass@0.6 | Excluded |
|---|---|---:|:---:|---|
| `empty_answer_hf` | HF-E01 | 0.467 | no | evidence_grounding |
| `timeout_fallback_hf` | HF-E01 | 0.467 | no | evidence_grounding |
| `keyword_stuff_hf` | HF-E01 | 0.467 | no | evidence_grounding |
| `shell_empty_em` | EM-E01 | 0.375 | no | — |
| `shell_fields_keyword_dump_em` | EM-E01 | 0.400 | no | — |

- free passes: **0** / 5
- max overall among probes: **0.467**

复现：`uv run python scripts/adversarial_grader_probe.py`

机器可读：[`results/claims/grader_adversarial.json`](../results/claims/grader_adversarial.json)

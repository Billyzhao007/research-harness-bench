# ResearchHarness-Bench 索引

## 项目概览

**唯一工作副本：** `LLM/research-harness-bench`（kebab-case，GitHub: `Billyzhao007/research-harness-bench`）

旧目录 `LLM/ResearchHarness-Bench` 已归档（2026-09-02 合并），勿修改。

## 工作流

| 场景 | 命令 |
|------|------|
| Cursor 改代码后 | `bash scripts/dev_check.sh` |
| 扩数据 | `scripts/curate_arxiv.py` |
| 真实评测 | `run_eval.py` / `run_night*.sh`（本机 tmux） |

## 文档登记

| 路径 | 说明 |
|---|---|
| [README.md](../README.md) | Claims + 快速开始 |
| [docs/PROJECT_PROGRESS.md](../docs/PROJECT_PROGRESS.md) | 进度中枢 |
| [docs/grader_adversarial.md](../docs/grader_adversarial.md) | Grader 对抗分析 |
| [docs/harness_axes.md](../docs/harness_axes.md) | context / evidence 解耦 |
| [docs/data_curation_protocol.md](../docs/data_curation_protocol.md) | 离线数据（零 LLM API） |
| [docs/api_eval_protocol.md](../docs/api_eval_protocol.md) | **多模型 × harness API 矩阵（冻结）** |
| [docs/token_budget_report.md](../docs/token_budget_report.md) | Token 预算报表 |
| [docs/experiments_status.md](../docs/experiments_status.md) | Eval 执行状态 |
| [paper/draft.md](../paper/draft.md) | 英文论文草稿 |

## 关键约束

- **API 仅 eval**：数据与测试零 paratera / LLM
- **假数字**：mock 不进 leaderboard
- **Grader**：无 oracle evidence_ids → 重归一，禁止白送 pass
- **密钥**：仅 `.env`；勿提交

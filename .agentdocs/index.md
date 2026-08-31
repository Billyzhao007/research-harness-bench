# ResearchHarness-Bench 索引

## 项目概览

独立新仓库：科研认知链 × harness 四轴 factorial 基准。旧目录 `LLM/ResearchHarness-Bench` **只读迁出源**，不在此仓修改。

## 文档登记

| 路径 | 说明 |
|---|---|
| [README.md](../README.md) | Claims + 快速开始 |
| [docs/TASK_SPEC.md](../docs/TASK_SPEC.md) | 任务 schema |
| [docs/grader_adversarial.md](../docs/grader_adversarial.md) | Grader 对抗分析 |
| [docs/harness_axes.md](../docs/harness_axes.md) | context_budget / evidence 解耦 |
| [docs/factorial_protocol.md](../docs/factorial_protocol.md) | 冻结实验协议 |
| [docs/experiments_status.md](../docs/experiments_status.md) | Night 执行状态 |
| [docs/human_eval/](../docs/human_eval/) | 人类校准协议与标注步骤 |
| [paper/draft.md](../paper/draft.md) | 英文论文草稿 |
| [paper/outline.md](../paper/outline.md) | 大纲 |

## 关键约束

- **假数字**：mock leaderboard 禁止入表；要么真跑要么删
- **Grader**：无 oracle `evidence_ids` 时剔除该维并重归一，禁止给满分
- **密钥**：仅 `.env` / 环境变量；勿打印、勿提交
- **旧仓不动**；本仓为唯一工作副本
- 每条 README claim 必须挂复现命令 + `results/claims/` 路径

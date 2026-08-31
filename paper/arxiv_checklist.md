# arXiv v1 准备清单

## 内容

1. 正文：按 `paper/outline.md` 填 Night1/2 结果
2. 补充：TASK_SPEC、factorial_protocol、human_eval protocol、SECURITY
3. Leaderboard：仅含真实 API 运行（标注 mock）

## 工程

```bash
# private repo（勿上传 .env）
bash scripts/create_private_repo.sh
```

## 投稿时间线

| 节点 | 日期 | 动作 |
|------|------|------|
| 两夜实验 | 2026-08-31 / 09-01 | 本计划 |
| 人类评测 | 2026-09 起 | 60 样本 |
| arXiv v1 | Week 12 | 公开预印本 |
| ICML 2027 | ~2027-01-22 | 主投 |
| NeurIPS 2027 D&B | 备投 | 数据集与基准轨道 |

## 已知风险（Red Team）

见 `docs/red_team/week1_critique.md` — P0 项须在投稿前关闭。

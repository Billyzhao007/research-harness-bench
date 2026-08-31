# ResearchHarness-Bench 进度中枢

> 最后更新：2026-08-31 ~17:50（Phase1 完成；等待 Night1）

## 角色看板

| 角色 | 当前任务 | 状态 | 产出 |
|------|----------|------|------|
| Orchestrator | 两夜 Sprint 调度 | in_progress | 本文件 |
| Validity | grader 硬化 + 对抗测试 | done | `rhb/graders/rule.py`, `tests/test_grader_adversarial.py` |
| Harness | minimal + sequential/replan | done | `rhb/harness/minimal.py`, reference 补全 |
| Data | 离线 arXiv + gold 50 | done | `scripts/curate_arxiv.py`, `data/v2/gold_50.jsonl` |
| Literature | related work + red team | done | `docs/related_work.md`, `docs/red_team/week1_critique.md` |
| Experiment | Night1/Night2 API Sprint | pending | `scripts/run_night1.sh`, `run_night2.sh` |
| Writing | 人类评测 / factorial / 论文 | done（协议层） | `docs/human_eval/`, `paper/` |

## 里程碑

| ID | 里程碑 | 目标日 | 状态 |
|----|--------|--------|------|
| M0 | MVP 36 题 + mock/真实 smoke | 已完成 | done |
| M1 | Phase1 零 API | 2026-08-31 21:00 前 | **done** |
| M2 | API Night 1 | 2026-08-31 21:00–09-01 09:00 | pending |
| M3 | API Night 2 | 2026-09-01 21:00–09-02 09:00 | pending |
| M4 | 人类评测 + factorial 协议 | 2026-09-02 起 | 协议 done；标注 pending |
| M5 | 论文 outline + arXiv 准备 | Week 7–12 | outline done |

## Token 预算（paratera）

| 窗口 | 时段 (GMT+8) | 硬上限 | 建议上限 | 用途 |
|------|--------------|--------|----------|------|
| Night 1 | 8/31 21:00 → 9/1 09:00 | 100M | ≤40M | 增强≤12题 + GLM-5.2 dev/test |
| Night 2 | 9/1 21:00 → 9/2 09:00 | 100M | ≤40M | 第二模型 + minimal vs reference |
| 其他时段 | — | **0** | **0** | 禁止 paratera；Cursor + `--mock` |

## 决策日志

| 日期 | 决策 | 原因 |
|------|------|------|
| 2026-08-31 | API 仅限 8/31 与 9/1 两夜 | 用户收紧额度窗口 |
| 2026-08-31 | Evidence grounding 只认 structured citation | 防 raw 泄漏刷分 |
| 2026-08-31 | gold_50 = 36 template + 14 arXiv | 外部效度，零 LLM 策展 |

## 验收清单（Phase1）

- [x] `docs/PROJECT_PROGRESS.md` 存在
- [x] `pytest -q` 全绿（含对抗测试）
- [x] `python run_eval.py --mock --split dev` 可跑
- [x] `rhb/harness/minimal.py` 可选用
- [x] `data/v2/gold_50.jsonl` 存在（50；arxiv 14）
- [x] `docs/related_work.md` 存在
- [x] `docs/red_team/week1_critique.md` 存在

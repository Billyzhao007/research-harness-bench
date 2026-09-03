# ResearchHarness-Bench 进度中枢

> 最后更新：2026-09-03（全量 eval matrix 完成）

## 唯一工作副本

```
/Users/yinqizhao/Documents/Code/LLM/research-harness-bench
```

旧目录 `ResearchHarness-Bench` 已归档，勿再修改。

## 角色看板

| 角色 | 状态 | 产出 |
|------|------|------|
| Validity | done | grader 修复 + 对抗测试 + claims |
| Harness | done | minimal + sequential/replan + 轴解耦 |
| Data | done | curate_arxiv gold_50（零 LLM API） |
| CI / llm_adapter | done | GitHub Actions + uv |
| Experiment | **done** | ikuncode 全量 matrix（6 runs + smoke） |
| Writing | in progress | paper draft 待填 ρ；人类标注 pending |

## 里程碑

| ID | 里程碑 | 状态 |
|----|--------|------|
| M0 | MVP + mock pipeline | done |
| M1 | Phase1 零 API + grader 修复 | done |
| M1b | 双仓合并 → research-harness-bench | done |
| M2 | 真实 eval dev+test（anchor gpt-5.5） | **done** |
| M3 | harness 消融 + 跨模型横评 | **done** |
| M4 | 人类 60 样本标注 | **ready**（template + sheet 已生成） |
| M5 | arXiv v1 / ICML 2027 | outline + 初版数字 done |

## API 使用纪律

- **日常开发**：`bash scripts/dev_check.sh` — **零 API**
- **数据**：`curate_arxiv.py` — arXiv HTTP 或模板，**零 LLM API**
- **评测**：`run_eval.py` / `run_eval_matrix.sh` — **唯一允许 LLM API 的入口**
- **禁止**：mock 分数进 leaderboard
- **Provider**：ikuncode（`OPENAI_BASE_URL=https://api.ikuncode.cc/v1`）

## 决策日志

| 日期 | 决策 |
|------|------|
| 2026-09-03 | 全量 matrix 完成：gpt-5.5/5.6-sol/5.6-terra × harness 消融 |
| 2026-09-02 | 合并双仓，canonical = research-harness-bench |
| 2026-09-02 | API 仅 eval；数据零 LLM；dev_check 一键门禁 |
| 2026-08-31 | grader 无 evidence_ids 时重归一，禁止白送 pass |

## Token 消耗（matrix 实测）

| 项 | tokens |
|---|---:|
| gpt-5.5 dev (41 tasks) | 900,109 |
| gpt-5.5 test ref/struct | 185,430 |
| gpt-5.5 test ref/inline | 150,888 |
| gpt-5.5 test min/inline | 52,879 |
| gpt-5.6-sol test | 58,417 |
| gpt-5.6-terra test | 54,881 |
| **合计** | **~1.46M** |

## 验收

- [x] `scripts/dev_check.sh`
- [x] pytest + adversarial probe
- [x] gpt-5.5 dev 41 真实 eval
- [x] minimal vs reference 真实消融
- [x] 三模型 test 横评
- [ ] 人类 60 样本标注 + grader ρ

# ResearchHarness-Bench 进度中枢

> 最后更新：2026-09-02（仓库合并 + Cursor-first 优化）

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
| Experiment | **pending** | 真实 eval（仅 run_eval API） |
| Writing | 协议 done | human_eval / paper draft |

## 里程碑

| ID | 里程碑 | 状态 |
|----|--------|------|
| M0 | MVP + mock pipeline | done |
| M1 | Phase1 零 API + grader 修复 | done |
| M1b | 双仓合并 → research-harness-bench | **done** |
| M2 | 真实 eval Night1（dev+test） | pending |
| M3 | 真实 eval Night2（消融） | pending |
| M4 | 人类 60 样本标注 | pending |
| M5 | arXiv v1 / ICML 2027 | outline done |

## API 使用纪律

- **日常开发**：`bash scripts/dev_check.sh` — **零 API**
- **数据**：`curate_arxiv.py` — arXiv HTTP 或模板，**零 LLM API**
- **评测**：`run_eval.py` / `run_night*.sh` — **唯一允许 paratera 的入口**
- **禁止**：`enhance_abstracts.py` 进主路径（已 deprecated，默认 `--enhance-max 0`）
- **禁止**：`run_baseline.py` 无 `--real` 时调 API
- **禁止**：mock 分数进 leaderboard

## 决策日志

| 日期 | 决策 |
|------|------|
| 2026-09-02 | 合并双仓，canonical = research-harness-bench |
| 2026-09-02 | API 仅 eval；数据零 LLM；dev_check 一键门禁 |
| 2026-08-31 | grader 无 evidence_ids 时重归一，禁止白送 pass |
| 2026-08-31 | gold_50 = template + arXiv 离线策展 |

## 验收

- [x] `scripts/dev_check.sh`
- [x] `run_night1.sh` / `run_night2.sh` eval-only
- [x] pytest + adversarial probe
- [ ] GLM-5.2 dev 27 真实 eval
- [ ] minimal vs reference 真实消融

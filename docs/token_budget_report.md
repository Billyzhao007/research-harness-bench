# Token 用量预算报表

> 生成命令：`python scripts/token_budget_report.py`  
> 单位：**bidirectional tokens**（paratera 计费方式）  
> 假设：reference/structured ≈ 4 calls/task × 7K；minimal ≈ 1.5 × 6K

---

## 默认矩阵（1 anchor dev + 3 models test + 3 harness ablations）

| # | 单元 | Split | 题数 | Runs | Calls/题 | Tok/Call | **小计** |
|---|------|-------|------|------|----------|----------|----------|
| 1 | Anchor dev reference/structured | dev | 27 | 1 | 4.0 | 7,000 | **756,000** |
| 2 | Anchor test reference/structured | test | 9 | 1 | 4.0 | 7,000 | **252,000** |
| 3 | Cross-model test (×2 非 anchor) | test | 9 | 2 | 4.0 | 7,000 | **504,000** |
| 4 | Ablation minimal/inline | test | 9 | 1 | 1.5 | 6,000 | **81,000** |
| 5 | Ablation reference/inline | test | 9 | 1 | 3.5 | 6,500 | **204,750** |
| 6 | Ablation structured (extra) | test | 9 | 0 | 4.0 | 7,000 | **0** |
| | | | | | | **合计** | **~1,797,750** |

**+20% 重试缓冲 → ~2.16M**  
**占 100M  nightly 预算 → ~2.2%**

---

## 场景对比

| 场景 | 模型数 (test) | 含 dev 27 | 预估总量 | 100M 占比 |
|------|---------------|-----------|----------|-----------|
| **最小**（1 模型，仅 test+ablation） | 1 | 否 | ~0.54M | 0.5% |
| **推荐**（3 模型 test + 1 dev） | 3 | 是 | ~1.8M | 1.8% |
| **扩展**（5 模型 test + 1 dev） | 5 | 是 | ~2.5M | 2.5% |
| **豪华**（3 模型各 dev 27） | 3 | 3× | ~4.5M | 4.5% |
| **不推荐**（5 模型各 dev 27） | 5 | 5× | ~7.5M | 7.5% |

用脚本生成：

```bash
python scripts/token_budget_report.py --models-dev 1 --models-test 3
python scripts/token_budget_report.py --models-dev 3 --models-test 5  # 豪华
python scripts/token_budget_report.py --json --models-dev 1 --models-test 4 > results/claims/token_plan.json
```

---

## 单 task 成本分解（reference/structured, RHB_FAST=0）

| 阶段 | 典型 calls | 说明 |
|------|------------|------|
| plan | 1 | 全能力 |
| retrieve (structured) | 1 | EM/CF/HF |
| branch | 0–1 | 仅 HypothesisFork |
| act | 1 | JSON 输出 |
| verify | 0–1 | 主要 ContradictionFind |
| recover | 0–0.2 | 偶发 JSON 修复 |
| **合计** | **3.5–5** | HF/CF 偏高 |

| Harness | Calls/题 | Tok/题 (估) |
|---------|----------|-------------|
| reference/structured | ~4.0 | 25K–35K |
| reference/inline | ~3.5 | 20K–30K |
| minimal/inline | ~1.5 | 8K–12K |

---

## 已消耗（历史 ledger 参考）

| 来源 | Tokens | 说明 |
|------|--------|------|
| 测试占位 | 1,000 | ledger 初始 |
| enhance EM-E01~E03 | ~7,555 | 已废弃路径，勿重复 |
| GLM-5.2 test smoke | ~50K（估） | 旧 grader，traces 可 regrade |

查询实时：

```bash
python scripts/token_status.py
cat results/token_ledger.json
```

---

## 预算纪律

1. 跑前：`token_budget_report.py` + `token_status.py`
2. 跑中：`RHB_TOKEN_ENFORCE=1`，串行，`eval_lock`
3. 跑后：对比 ledger 与预估，写入 `docs/experiments_status.md`
4. **禁止**：enhance_abstracts、llm_judge、并行 run_eval

---

## 模型选型与成本无关项

Token 用量主要由 **题数 × harness 阶段数** 决定，与模型名称无关（同 API 路由下）。  
选模型时优先 paratera **可用 + 单价**，不必绑定 GLM-5.2。

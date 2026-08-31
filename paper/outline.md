# ResearchHarness-Bench — 论文 Outline（ICML 2027）

## Title (draft)

**ResearchHarness-Bench: Factorial Evaluation of Agent Harnesses on Scientific Reasoning Chains**

## Abstract（要点）

- 问题：现有 agent/harness 基准偏 tool-use / coding，缺少科研认知链评测
- 方法：三能力（HypothesisFork / EvidenceMerge / ContradictionFind）× harness 四轴 factorial
- 指标：task success + evidence grounding + branch utility + efficiency + trace completeness
- 发现：（Night1/2 填入）minimal vs reference；structured evidence 增益分层
- 贡献：开源协议 + token ledger + 硬化 grader

## 1. Introduction

- 科研 agent 需求上升；harness（脚手架）影响未系统测量
- Gap vs PawBench / SWE-bench / ScienceAgentBench
- 本文贡献列表（见 `docs/related_work.md`）

## 2. Related Work

- 映射 `docs/related_work.md`

## 3. Benchmark Design

### 3.1 Task taxonomy
### 3.2 Oracle & rubric（硬化后防泄漏）
### 3.3 Harness axes（context / branch / evidence / recovery）
### 3.4 Data：template + arXiv gold_50 → 200

## 4. Experimental Protocol

- Factorial 冻结协议（`docs/factorial_protocol.md`）
- Token budget / eval lock / 可复现
- Human calibration（`docs/human_eval/`）

## 5. Results

- Model × harness 热力图（Fig3）
- Capability 分层
- Ablation：minimal vs reference
- Failure taxonomy + case study

## 6. Analysis & Discussion

- 何时 harness 有用 / 有害
- Grader validity（ρ）
- Limitations：合成效度、两夜 API 样本有限

## 7. Conclusion

## Figures（草稿意图）

| ID | 内容 | 文件 |
|----|------|------|
| Fig1 | 科研认知链 + 四轴 | `paper/figures/fig1_overview.md` |
| Fig2 | 任务分布雷达 | `paper/figures/fig2_coverage.md` |
| Fig3 | Model×Harness 热力图 | Night 后填数 |
| Fig4 | 失败 taxonomy | traces 挖掘 |

## arXiv v1 检查清单

- [ ] 匿名/非匿名版本
- [ ] 代码 private → 公开 card
- [ ] leaderboard.md 真实实验
- [ ] reproducibility appendix
- [ ] 补充材料：协议 + human pack

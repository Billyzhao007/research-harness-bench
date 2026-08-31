# Related Work: ResearchHarness-Bench (RHB)

> 面向顶会投稿的文献定位草稿（ICML / NeurIPS Datasets & Benchmarks）。  
> 中文论述为主，基准名与能力术语保留英文。

---

## 1. Contribution 定位

**ResearchHarness-Bench (RHB)** 评测的不是「单个 LLM 会不会写论文」，而是 **Agent Harness（编排层）在科研想法验证工作流中的行为差异**。我们把科研认知链拆成三个可独立打分、可与 harness 配置交叉的能力轴：

| Capability | 测什么 | 典型失败模式 |
|------------|--------|--------------|
| **HypothesisFork** | 可证伪假设分叉 + 验证步骤设计 | 重复假设、不可操作的 validation、无分支价值 |
| **EvidenceMerge** | 多摘要综合 + 引用 grounding | 幻觉引用、忽略反对证据、结论无 open questions |
| **ContradictionFind** | 跨文献矛盾定位 + reconciliation 实验 | 漏检冲突、原因空泛、实验不可执行 |

同时，RHB 对 harness 做 **四轴 factorial**（而非只报单一默认管线）：

| 轴 | 选项 | 科学问题 |
|----|------|----------|
| `context_budget` | 可变 token 上限 | 长上下文是否真正提升证据链完整性 |
| `branch_policy` | `parallel` / `sequential` / `none` | 分叉策略是否改变假设多样性与效率 |
| `evidence_store` | `inline` / `structured` | 结构化证据库是否改善 grounding |
| `recovery` | `none` / `retry_once` / `replan` | 格式失败恢复是否掩盖或放大推理错误 |

**一句话贡献：** RHB 是首个把「科研认知链三能力」与「harness 四轴 factorial」显式正交的评测，补足现有 tool-use / 代码执行 / 端到端科研 Agent 基准在 *编排层因果* 上的空白。

与 PawBench / Harness-Bench 的关系是 **互补而非替代**：通用 harness 任务测工具调用与完成率；RHB 测文献驱动推理、证据链与矛盾审计，并可向上游贡献 research cognition task slice（见 `contrib/pawbench/`）。

---

## 2. 相关基准对照

### 2.1 Harness / Agent 编排评测

| Benchmark | 核心评测对象 | 与 RHB 的关系 |
|-----------|--------------|---------------|
| **PawBench / Harness-Bench** | 通用 agent harness：tool-use、多步完成、编排鲁棒性 | RHB 复用「测 harness 而非只测模型」的理念，但任务域切换到科研认知链；四轴 factorial 与能力标签正交，便于归因到 `branch_policy` / `evidence_store` 等配置，而非笼统的 pass rate |
| **AgentBench** | 多环境 agent（OS、DB、知识、游戏等）的端到端成功率 | 强调环境交互广度；RHB 固定文献式输入与结构化 JSON 输出，强调证据 grounding 与矛盾审计，而非环境探索 |

**差异化要点：** 现有 harness 基准很少要求 *citation-faithful* 的多文档综合，也很少把「假设分叉策略」作为可消融实验因子。RHB 的 grader 以 oracle 字段、evidence id、矛盾关键词为主，便于复现与对抗测试。

### 2.2 软件工程与代码执行

| Benchmark | 核心评测对象 | 与 RHB 的关系 |
|-----------|--------------|---------------|
| **SWE-bench**（及 Verified / Lite 变体） | 真实 GitHub issue → patch，单元测试判定 | 强执行反馈环；RHB 弱化「写代码能否跑通」，强化「文献前提下假设是否可分叉、证据是否可追溯」 |
| **LiveCodeBench** | 持续更新的竞赛式代码生成，防污染 | 时间切片与污染控制值得借鉴；RHB 当前以合成 + LLM 增强摘要为主，污染风险不同，但同样需要版本化数据与 held-out variant |

**差异化要点：** 科研早期想法验证往往 *没有* 可执行 oracle 测试；RHB 用结构化 oracle（字段完备性、引用 id、矛盾点）近似可复现打分，而不是依赖仓库 CI。

### 2.3 科学 / 研究 Agent 基准

| Benchmark | 核心评测对象 | 与 RHB 的关系 |
|-----------|--------------|---------------|
| **ScienceAgentBench** | 科学数据分析与编程工作流（工具、代码、结果正确性） | 侧重「把科学计算任务做完」；RHB 侧重「想法层」：假设、证据综合、矛盾，不要求跑通 notebook |
| **PaperBench** | 复现论文级实验与工程交付 | 端到端、高成本、强执行；RHB 刻意切到 *pre-experiment* 认知步骤，成本更低、因子更可控 |
| **MLAgentBench** | ML 实验规划与迭代（调参、训练、指标） | 闭环在实验平台；RHB 闭环在摘要集合与 JSON 方案，适合研究 harness 如何组织证据与分支 |

**差异化要点：** 上述基准多为「科研工程闭环」；RHB 明确声称评测对象是 **harness 对科研认知子技能的调制效应**，并用 factorial 设计回答「哪个轴在哪个能力上有效」。

### 2.4 偏好与竞技场式评测

| Benchmark | 核心评测对象 | 与 RHB 的关系 |
|-----------|--------------|---------------|
| **Arena-Hard** | 困难对话 prompt 上的偏好 / Elo 型比较 | 强信号、弱过程可解释性；RHB 拒绝纯偏好判优劣，要求 trace、rationale 与 grounding 指标，服务机制分析而非榜单刷分 |

**差异化要点：** Arena-Hard 回答「哪个聊天模型更受偏好」；RHB 回答「同一模型下，换 harness 轴是否系统性改变科研认知表现」。

---

## 3. 正交能力地图（设计视角）

```
                    执行闭环强 ←————————————————→ 认知/证据强
  SWE-bench / LiveCodeBench          ScienceAgentBench / PaperBench / MLAgentBench
         │                                        │
         │         AgentBench（多环境）            │
         │                                        │
         └──────── PawBench / Harness-Bench ──────┘
                              │
                              │  RHB 切入点：
                              │  HypothesisFork × EvidenceMerge × ContradictionFind
                              │  ⊗ harness 四轴 factorial
                              ▼
                    「编排层因果」可消融、可归因
```

RHB **不宣称**覆盖论文写作、实验复现或真实实验室操作；这些由 PaperBench / ScienceAgentBench 等承担。RHB 的价值在于：当社区讨论「更好的 research agent harness」时，能提供与通用 tool-use 不同的、可重复的科研认知压力测试。

---

## 4. 指标与协议层面的对照

| 维度 | 常见基准做法 | RHB 做法 |
|------|--------------|----------|
| 成功定义 | 测试通过 / 环境 reward / 偏好胜率 | Task Success（oracle 字段/关键词）+ Evidence Grounding + Branch Utility 等复合指标 |
| 过程可见性 | 常只报最终分 | Trace Completeness：每步 rationale；harness phase（plan→retrieve→branch→act→recover→verify）可配置 |
| 实验设计 | 多模型横比 | **同模型 × 四轴 factorial**，把方差归因到 harness |
| 数据 | 真实 issue / 论文 / 题库 | 模板生成 + LLM 增强摘要 + human spot-check；dev/test 按 variant 持出 |
| 上游生态 | 独立榜单 | 可向 PawBench 贡献 research cognition slice，降低「又一个孤岛基准」风险 |

Pass 阈值约定：`overall >= 0.6`（见 `docs/TASK_SPEC.md`）。主指标可游戏性需通过对抗用例与人类协议持续硬化——见 `docs/red_team/week1_critique.md`。

---

## 5. 定位陈述（可直接改写入论文 Related Work / Intro）

Existing agent benchmarks largely evaluate either **tool-use and harness robustness** (PawBench / Harness-Bench, AgentBench), **executable correctness** (SWE-bench, LiveCodeBench), or **end-to-end scientific/ML workflows** (ScienceAgentBench, PaperBench, MLAgentBench). Preference arenas such as Arena-Hard capture human judgments but provide limited process-level attribution. **ResearchHarness-Bench (RHB)** targets a complementary gap: *research cognition under harness control*. We factorize tasks into **HypothesisFork**, **EvidenceMerge**, and **ContradictionFind**, and evaluate them under a **four-axis harness factorial** (`context_budget`, `branch_policy`, `evidence_store`, `recovery`). This design enables causal claims about which orchestration choices improve evidence-grounded scientific reasoning, rather than only which base model tops a leaderboard.

---

## 6. 写作备忘（投稿时）

- 主投叙事建议：**Datasets & Benchmarks** 或方法+基准混合——核心卖点是 factorial 归因，而非「又一个更大的科研 Agent 榜」。
- 与 PawBench 的表述统一为 **complementary slice**，避免贬低通用 harness 评测。
- 明确 negative space：不声称替代 SWE-bench / PaperBench；人类评测与真实 arXiv 策展是后续威胁效度工作，而非本文唯一贡献。
- 引用时核对各基准最新版本名（Verified、Lite、更新切分），避免审稿人抓版本过时。

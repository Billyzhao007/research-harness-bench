# Week-1 Red Team Critique（审稿人视角）

> 对照 **Harness-Bench / PawBench 类「测 harness 而非只测模型」** 的审稿期待：任务效度、grader 不可游戏性、因子可归因、复现与泄漏、与上游生态关系。  
> 每条：**拒稿理由 → 为何致命 → 缓解方案（本周可做 / 中期）**。

---

## 审稿标准锚点（Harness-Bench 风格）

1. **测的是 harness 吗？** 还是模型能力换皮？  
2. **指标能否被廉价刷分？**（格式填充、关键词堆砌、假引用）  
3. **消融是否因果？** factorial 是否 confound？  
4. **数据从哪来？** 合成偏差、泄漏、污染  
5. **结论能否指导构建更好的 harness？** 而非只多一个榜  

---

## 10 条高风险拒稿理由与缓解

### R1. 「这是模型评测，不是 harness 评测」

**理由：** 三能力（HypothesisFork / EvidenceMerge / ContradictionFind）看起来像科研 LLM 能力测试；若只报多模型排名、固定单一 harness，审稿人会认为与 Harness-Bench 定位不符。  

**为何致命：** 投稿叙事与实验设计不一致，贡献被降级为「小规模 QA」。  

**缓解：**  
- 本周：所有主表以 **同模型 × 四轴 factorial** 为主；模型横比降为附录。  
- 中期：提供 `minimal` vs `reference` harness 对比，写清「编排差异 → 指标差异」的因果链。

---

### R2. 「Grader 可游戏：堆字段 / 堆关键词即可过线」

**理由：** Task Success 依赖 oracle 字段与关键词命中时，模型可输出模板化 JSON 刷 `overall >= 0.6`。  

**为何致命：** Harness-Bench 审稿极重视 *anti-gaming*；可游戏指标会否定整个基准。  

**缓解：**  
- 本周：对抗测试（空假设、重复分支、伪造 evidence id、矛盾关键词乱贴）；Evidence Grounding / Branch Utility 权重不可被 Success 单独淹没。  
- 中期：人类协议抽检 + 对抗集 held-out；必要时 LLM-judge 仅作辅分并报告相关。

---

### R3. 「Evidence Grounding 只检查 id 存在，不检查引用语义」

**理由：** 引用了正确 `abstract_id` 但结论与摘要无关，仍得高分。  

**为何致命：** 「grounding」名不副实，科学效度被质疑。  

**缓解：**  
- 本周：在文档与局限中诚实声明「id-level grounding」；ContradictionFind 增加 verify phase 交叉检查。  
- 中期：抽样语义一致性（人类或受限 LLM-judge）；oracle 增加必引证据子集与必避幻觉集。

---

### R4. 「合成 / LLM 增强数据缺乏生态效度」

**理由：** 模板生成 + 增强摘要 ≠ 真实科研文献决策；ScienceAgentBench / PaperBench 审稿人会打「玩具任务」。  

**为何致命：** D&B track 要求任务代表真实分布或明确边界。  

**缓解：**  
- 本周：Related Work / Limitations 写清 *pre-experiment cognition* 边界；标注 `template` / `llm_enhanced` / `human_verified`。  
- 中期：离线 arXiv 策展子集 + 人类 gold；报告合成→真实迁移相关或误差带。

---

### R5. 「四轴 factorial 未控制 confounds / 未做多重比较」

**理由：** `context_budget` 与 `evidence_store` 可能共变；多配置比较无校正会被说「p-hacking」。  

**为何致命：** 「可归因」是 RHB 相对 Harness-Bench 的卖点，统计不严谨则卖点崩塌。  

**缓解：**  
- 本周：实验协议预注册式写清：主效应轴、固定其他轴的默认值、报告完整 factorial 表而非只挑显著格。  
- 中期：固定随机种子、多次 rerun、置信区间；预先指定主假设（如 structured store → grounding）。

---

### R6. 「规模太小（dev 27 / test 9），结论不稳定」

**理由：** 相对 SWE-bench / Arena-Hard，题量过小；variant 持出仍可能方差爆炸。  

**为何致命：** 「基准」需要统计功效；否则像 demo。  

**缓解：**  
- 本周：诚实报告置信区间与逐题表；不把小样本差异写成强结论。  
- 中期：扩到 gold_50+ 与更多 domain；bootstrap；难度×能力分层报告。

---

### R7. 「与 PawBench 关系不清：贡献切片还是重复造轮子？」

**理由：** 同时谈「互补 PawBench」又独立建榜，审稿人怀疑碎片化。  

**为何致命：** 社区贡献叙事若空转，会被问「为何不直接 PR 上游」。  

**缓解：**  
- 本周：`contrib/pawbench/` 保持可导出切片与 schema 映射；Related Work 统一 *complementary slice* 表述。  
- 中期：真实开 Issue/PR 或书面对接记录；论文写清 RHB 完整 factorial vs 上游 slice 的职责边界。

---

### R8. 「缺少人类基线 / 人类一致性，不知难度是否合理」

**理由：** 无人类表现时，0.6 阈值与 hard 标签主观；Harness 类工作常被要求 human ceiling。  

**为何致命：** 无法区分「任务过易」与「harness 真有效」。  

**缓解：**  
- 本周：制定人类评测协议草案（时间盒、输出 schema、与 grader 对齐方式）。  
- 中期：小样本专家标注（至少 variant=1）；报告人机相关与主要分歧类型。

---

### R9. 「Recovery 轴测的是 JSON 修复，不是科研推理」

**理由：** `retry_once` / `replan` 可能只抬高格式分，审稿人认为与科研认知无关，稀释贡献。  

**为何致命：** 四轴中若一轴「假相关」，整篇 factorial 故事受损。  

**缓解：**  
- 本周：分指标报告——recovery 主要影响 Trace/解析成功率，不应用 Success 单独吹捧。  
- 中期：构造「格式正确但推理错误」的陷阱题，证明 recovery 不会系统性抬高错误结论。

---

### R10. 「泄漏与污染：增强模型 / 评测模型同源或数据进训练」

**理由：** LLM 增强摘要若与评测模型同族，或任务日后进预训练，分数虚高；LiveCodeBench 式污染叙事会被拿来对比。  

**为何致命：** 排行榜不可信。  

**缓解：**  
- 本周：记录数据 provenance、增强模型 id、评测模型列表；禁止把 raw prompts 无版本散落。  
- 中期：时间持出与污染声明；增强与评测模型强制异构；私有 test 与公开 dev 分离策略写进 SECURITY / 发布说明。

---

## 优先级矩阵（Week-1 行动）

| 优先级 | 条目 | Week-1 最小动作 |
|--------|------|-----------------|
| P0 | R2, R1 | 对抗 grader 测试 + 主表改为 factorial |
| P0 | R5 | 书面实验协议：默认轴与完整表 |
| P1 | R3, R9 | 局限声明 + 分指标解读 recovery |
| P1 | R4, R6 | 数据标签 + 小样本诚实报告 |
| P2 | R7, R8, R10 | 上游表述、人类协议草案、provenance 日志 |

---

## 一句话自检（投递前）

若审稿人只问三句——**(1) 你测 harness 的证据？(2) grader 如何防刷？(3) 四轴里哪个轴在哪个能力上因果有效？**——当前稿件能否用图表各答一句？答不全则尚未达到 Harness-Bench 级可发表标准。

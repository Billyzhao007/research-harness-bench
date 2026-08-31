# PawBench Research Task Slice Contribution

本目录包含向 [PawBench](https://github.com/agentscope-ai/PawBench) 提交的 research workflow 任务切片。

## 内容

- `tasks_slice.jsonl` — 12 道 research cognition 任务（每能力 4 题，覆盖 easy/medium/hard + variant）
- `CONTRIBUTION.md` — 上游 PR / Issue 说明

## 任务映射

| RHB Capability | PawBench 标签建议 | 说明 |
|---|---|---|
| HypothesisFork | `research-planning` | 假设生成与实验设计 |
| EvidenceMerge | `literature-synthesis` | 多摘要证据综合 |
| ContradictionFind | `consistency-audit` | 跨摘要矛盾定位 |

## 复用方式

```bash
# 从 RHB dev split 导出 PawBench 兼容切片
python scripts/export_pawbench_slice.py
```

## 提交步骤

1. 在 PawBench 仓库开 Issue，附上本切片任务样例与 grader 说明
2. 按 PawBench task schema 转换字段（见 `CONTRIBUTION.md`）
3. 提交 PR，包含：
   - 任务 JSON
   - grader 适配（rule-based，可复用 RHB `rhb/graders/rule.py` 逻辑）
   - 最小复现命令

## 状态

- [x] 任务切片生成
- [x] grader 逻辑文档化
- [ ] 等待 PawBench maintainer 确认 schema
- [ ] 上游 PR 合并

# 数据策展协议（Data Curation Protocol）

## 目标

构建可复现的 gold set（≥50）与后续 full set（200+），混合 **模板合成** 与 **真实 arXiv 摘要**。

## 原则

1. **零 LLM API**（策展阶段）：arXiv Atom API（HTTP）或本地模板；Cursor 可完成全部扩展。
2. **可追溯**：`metadata.source ∈ {template, arxiv, template_expand}`。
3. **无 oracle 泄漏**：输入不含 oracle 字段；grader 只认 structured citation。
4. **人工抽检**：variant=1 与 ARX 题优先进入人类评测池。

## 管线

```bash
uv run python scripts/generate_data.py
uv run python scripts/curate_arxiv.py --output data/v2/gold_50.jsonl --also-split
uv run python scripts/curate_arxiv.py --no-arxiv --output data/v2/gold_50.jsonl  # 离线
```

## 质量门槛

| 检查项 | 标准 |
|--------|------|
| 条数 | gold_50 = 50 |
| 能力 | HF / EM / CF 均存在 |
| validate_task | dev_check 内抽样通过 |

## 已废弃

- ~~`enhance_abstracts.py`~~ — 不再作为 Night 主路径；如需历史兼容，`nightly_polish.py --enhance-max N`（默认 0）。

## 扩到 200

- 继续 arXiv 查询 + 模板 variant（Cursor 离线）
- hidden test 50：oracle 私有

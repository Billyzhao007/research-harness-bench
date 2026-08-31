# 数据策展协议（Data Curation Protocol）

## 目标

构建可复现的 gold set（≥50）与后续 full set（200+），混合 **模板合成** 与 **真实 arXiv 摘要**，支持 EvidenceMerge / ContradictionFind 的外部效度。

## 原则

1. **零 paratera / LLM API**（策展阶段）：仅用 arXiv 公共 Atom API（HTTP）或本地模板。
2. **可追溯**：每条任务 `metadata.source ∈ {template, arXiv, template_expand}`；arXiv 条目记录 `arxiv_ids`。
3. **不改 oracle 泄漏**：输入 abstracts 不含 `oracle` 字段；评测端不得把 raw 中偶然出现的 id 算作 citation。
4. **人工抽检**：variant=1 与 ARX 任务优先进入人类评测池。

## 管线

```bash
export PYTHONPATH=.
# 在线策展（礼貌限速 sleep=3s）
python scripts/curate_arxiv.py --output data/v2/gold_50.jsonl --also-split

# 离线兜底（无网络）
python scripts/curate_arxiv.py --no-arxiv --output data/v2/gold_50.jsonl
```

步骤：

1. 生成 36 题模板（`rhb/synth/generate.py`）
2. 按查询列表拉取 arXiv 摘要，去重
3. 组装 ≤14 道 EM-ARX / CF-ARX 题 → **gold_50**
4. 可选：拆 `data/v2/dev` / `data/v2/test`

## 质量门槛（gold）

| 检查项 | 标准 |
|--------|------|
| 条数 | 恰好 50 |
| 能力覆盖 | HF / EM / CF 均存在 |
| 摘要长度 | ARX 单条 abstract 截断 ≤900 字 |
| ID 格式 | `[TASK-A#]` 与 `oracle.evidence_ids` 一致 |
| 重复 | 同 `arxiv_id` 不跨任务重复使用优先 |

## Night 1 增强边界

- 仅允许对 **EM/CF ≤12 题** 调用 `enhance_abstracts.py`（paratera）
- 增强结果写入 `data/enhanced/`，不得覆盖未备份的 gold

## 后续扩到 200

- 继续 arXiv 查询扩展 + 模板 variant
- hidden test 50：oracle 不公开，仅私有 CI

# API 评测协议（多模型 × Harness Factorial）

> 冻结版 · 2026-09-03  
> 原则：**API 仅用于 `run_eval`**；数据与开发零 LLM API。

---

## 1. 实验问题（二维正交）

| 维度 | 回答什么 | 优先级 |
|------|----------|--------|
| **Harness 四轴** | 同模型下，编排如何改变科研认知表现？ | **主表 P0** |
| **Model 横评** | 不同模型在固定 harness 下表现如何？ | **主表 P0**（你要求保留） |
| 交互 Model×Harness | 某 harness 增益是否模型无关？ | 附录 / 分层分析 |

---

## 2. 冻结配置（所有 run 必须一致）

### 2.1 软件

| 项 | 固定值 | 验证 |
|----|--------|------|
| Python | ≥3.11，推荐 `uv sync` 锁 `uv.lock` | `run_manifest.json` → `software.python` |
| 包版本 | `openai`, `pydantic` 由 lock 决定 | manifest → `software.*` |
| RHB 代码 | 单次 batch 内 **同一 git commit** | manifest → `git.commit`, `dirty=false` |
| 数据 | 同一 `tasks.jsonl` SHA256 | manifest → `data.tasks_sha256` |
| Grader | 当前 `rule.py`（修复版） | `pytest tests/test_grader_adversarial.py` |

### 2.2 Harness / LLM 调用

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `RHB_FAST` | `0` | 完整多阶段 harness |
| `temperature` | `0.2` | reference + minimal 硬编码 |
| `context_budget` | `8000` | = LLM `max_tokens` |
| `evidence_char_limit` | `12000` | structured 注入上限 |
| `branch_policy` | `parallel` | 主配置；消融可改 |
| `recovery` | `retry_once` | 主配置 |
| `evidence_store` | 见矩阵 | inline vs structured |
| `--llm-judge` | **禁止** | 避免双倍 API |

### 2.3 硬件 / 运行环境

| 规则 | 原因 |
|------|------|
| **同一台机器**跑完整个 matrix | 避免 OS/网络差异 |
| **同一 tmux session**，串行 | `eval_lock` 防并行 |
| **同一 `OPENAI_BASE_URL`**（paratera） | 路由一致 |
| 记录 `platform.platform()` | manifest 自动写入 |
| 不在 batch 中途 `git pull` / 改依赖 | commit dirty 会标记 |

> 说明：API 后端硬件（GPU 型号）不可控，论文中写 *provider-side inference*；我们能控的是 **客户端环境 + 调用参数 + 数据版本**。

---

## 3. 评测矩阵（推荐默认）

设 `RHB_EVAL_MODELS="ModelA ModelB ModelC"`，`RHB_ANCHOR_MODEL=ModelA`。

| Phase | run_id | split | model | harness | evidence_store | 题数 |
|-------|--------|-------|-------|---------|----------------|------|
| A1 | `{A}_dev_ref_struct` | dev | Anchor | reference | structured | 27 |
| A2 | `{A}_test_ref_struct` | test | Anchor | reference | structured | 9 |
| B1 | `{A}_test_min_inline` | test | Anchor | minimal | inline | 9 |
| B2 | `{A}_test_ref_inline` | test | Anchor | reference | inline | 9 |
| C* | `{M}_test_ref_struct` | test | 每个非 Anchor 模型 M | reference | structured | 9 |

\* Phase C = 多模型横评，**仅 test 9 题**（成本控制）。

**不默认跑：** 每个模型 dev 27（除非预算充裕且需「模型×能力」细表）。

---

## 4. 执行命令

### 4.1 预算预览（零 API）

```bash
python scripts/token_budget_report.py --models-dev 1 --models-test 3
python scripts/token_budget_report.py --json --models-dev 1 --models-test 4
```

### 4.2 一键 matrix（真实 API，tmux）

```bash
cd research-harness-bench
source .venv/bin/activate   # 或 uv sync
set -a && source .env && set +a
export PYTHONPATH=.
export RHB_TOKEN_ENFORCE=1
export RHB_FAST=0
export RHB_EVAL_MODELS="DeepSeek-V3.2 GLM-4-Flash YourModel3"
export RHB_ANCHOR_MODEL="DeepSeek-V3.2"

tmux new -s rhb-matrix
bash scripts/run_eval_matrix.sh 2>&1 | tee results/matrix_run.log
```

### 4.3 单条复现

```bash
python run_eval.py --split test --model MODEL --harness reference \
  --evidence-store structured --data-dir data/v2 \
  --run-id MODEL_test_ref_struct
```

每次 run 产出：`results/runs/{run_id}/run_manifest.json` + `results.json` + `traces.jsonl`。

---

## 5. 产出与论文映射

| 产物 | 论文章节 |
|------|----------|
| Phase A | 主结果：Anchor 全 split 画像 |
| Phase B | Harness 消融（minimal vs reference；inline vs structured） |
| Phase C | Model 横评表（test 9） |
| `run_manifest.json` | Reproducibility appendix |
| `docs/factorial_results.md` | 配对差值 + bootstrap CI |

---

## 6. 验收清单（跑 API 前）

- [ ] `bash scripts/dev_check.sh` 全绿
- [ ] `git status` clean（或 manifest 接受 dirty 并记录）
- [ ] `python scripts/token_budget_report.py` 总量 < 预算 × 80%
- [ ] `.env` 中模型名与 paratera 可用列表一致
- [ ] tmux 会话就绪，不会中途断连

---

## 7. 与旧 Night1/Night2 的关系

| 脚本 | 状态 | 替代 |
|------|------|------|
| `run_night1.sh` | 保留（单模型快捷） | 可用 matrix Phase A |
| `run_night2.sh` | 保留（单模型消融） | 可用 matrix Phase B |
| **`run_eval_matrix.sh`** | **推荐主入口** | 含多模型 Phase C |

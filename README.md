# ResearchHarness-Bench

**ResearchHarness-Bench (RHB)** 评测 Agent Harness 在科研认知链（假设分叉、证据综合、矛盾检测）上的表现，并做四轴 factorial 归因。

> API 密钥仅放本地 `.env`，勿提交。详见 [docs/SECURITY.md](docs/SECURITY.md)。

## 工作方式（Cursor-first）

| 阶段 | 工具 | API |
|------|------|-----|
| 开发 / 测试 / 数据策展 | Cursor + `scripts/dev_check.sh` | **零** |
| 真实模型评测 | 本机 tmux + `run_eval.py` / `run_night*.sh` | **仅 eval** |

数据扩展用 **离线** `scripts/curate_arxiv.py`（arXiv HTTP + 模板），**不用** LLM 增强摘要。

## Claims（每条可复现）

| Claim | 复现命令 | 结果文件 |
|---|---|---|
| 对抗探测在 grader 修复后 0 次白送 pass（阈值 0.6） | `uv run python scripts/adversarial_grader_probe.py` | [`results/claims/grader_adversarial.json`](results/claims/grader_adversarial.json) |
| 规则 grader 对抗单测通过 | `uv run pytest tests/test_grader_adversarial.py` | pytest 输出 |
| 本地开发门禁（零 API） | `bash scripts/dev_check.sh` | 终端输出 |
| Leaderboard 不含 mock 模型行 | `uv run python scripts/generate_leaderboard.py` | [`leaderboard.md`](leaderboard.md) |

## 快速开始

```bash
cd research-harness-bench   # 唯一工作副本（kebab-case）
cp .env.example .env        # 仅真实 eval 时需要
uv sync --group dev
bash scripts/dev_check.sh   # 日常 Cursor 改完跑这个
```

## Harness 四轴（已解耦）

| 轴 | 选项 | 作用 |
|----|------|------|
| `context_budget` | int | LLM `max_tokens`（输出上限） |
| `evidence_char_limit` | int | structured evidence 注入字符上限 |
| `branch_policy` | parallel/sequential/none | 假设分叉策略 |
| `evidence_store` | inline/structured | 证据结构化存储 |
| `recovery` | none/retry_once/replan | JSON 失败恢复 |

详见 [docs/harness_axes.md](docs/harness_axes.md)、[docs/factorial_protocol.md](docs/factorial_protocol.md)。

## 数据（零 LLM API）

```bash
uv run python scripts/generate_data.py
uv run python scripts/curate_arxiv.py --output data/v2/gold_50.jsonl --also-split
# 离线兜底：--no-arxiv
```

协议：[docs/data_curation_protocol.md](docs/data_curation_protocol.md)

## 真实评测（仅此处用 API）

在本机 **tmux** 中运行（勿依赖 Cursor Agent 后台）：

```bash
set -a && source .env && set +a
export PYTHONPATH=. RHB_TOKEN_ENFORCE=1 RHB_FAST=0

# Night 1：GLM-5.2 dev + test
bash scripts/run_night1.sh

# Night 2：第二模型 + minimal vs reference 消融
bash scripts/run_night2.sh

# 或单条
uv run python run_eval.py --split test --model GLM-5.2 --evidence-store structured
```

进度监控：

```bash
uv run python scripts/watch_progress.py              # 终端
uv run python scripts/watch_progress.py --web          # http://127.0.0.1:8765
tail -f results/night1_run.log
```

`run_baseline.py` **默认 mock**；真实 API 须显式 `--real`。

## 人类效度

```bash
uv run python scripts/fill_human_eval_outputs.py   # 离线填 mock 输出
# 人工 labels：docs/human_eval/ANNOTATION_STEPS.md
uv run python scripts/calibrate_grader.py
```

## 文档

- [docs/PROJECT_PROGRESS.md](docs/PROJECT_PROGRESS.md) — 进度中枢
- [docs/TASK_SPEC.md](docs/TASK_SPEC.md)
- [docs/grader_adversarial.md](docs/grader_adversarial.md)
- [paper/draft.md](paper/draft.md)

## 旧目录说明

`LLM/ResearchHarness-Bench`（PascalCase）已归档，请只在本仓 `research-harness-bench` 工作。

## License

MIT

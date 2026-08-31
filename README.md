# ResearchHarness-Bench

**ResearchHarness-Bench (RHB)** 评测 Agent Harness 在科研认知链（假设分叉、证据综合、矛盾检测）上的表现，并做四轴 factorial 归因。

> API 密钥仅放本地 `.env`，勿提交。详见 [docs/SECURITY.md](docs/SECURITY.md)。

## Claims（每条可复现）

| Claim | 复现命令 | 结果文件 |
|---|---|---|
| 对抗探测在 grader 修复后 0 次白送 pass（阈值 0.6） | `uv run python scripts/adversarial_grader_probe.py` | [`results/claims/grader_adversarial.json`](results/claims/grader_adversarial.json) |
| 规则 grader 对抗单测通过 | `uv run pytest tests/test_grader_adversarial.py` | pytest 输出 |
| 全量单元测试通过 | `uv run pytest` | CI `test` / 本地 pytest |
| Leaderboard 不含 mock 模型行 | `uv run python scripts/generate_leaderboard.py` | [`leaderboard.md`](leaderboard.md) |

## 快速开始

```bash
cd research-harness-bench
cp .env.example .env   # 填入本地 API，勿提交
uv sync --group dev
uv run pytest
uv run python scripts/adversarial_grader_probe.py
# 离线 mock 评测
uv run python run_eval.py --split test --model mock-model --mock --limit 3
```

要求：Python ≥ 3.11，推荐 `uv`。

## Harness 四轴（已解耦）

| 轴 | 选项 | 作用 |
|----|------|------|
| `context_budget` | int | **LLM `max_tokens`（输出上限）**，不再当 evidence 字符截断 |
| `evidence_char_limit` | int | structured store 注入 ACT 的字符上限（与上正交） |
| `branch_policy` | parallel/sequential/none | 假设分叉策略 |
| `evidence_store` | inline/structured | 证据结构化存储 |
| `recovery` | none/retry_once/replan | JSON 失败恢复 |

详见 [docs/factorial_protocol.md](docs/factorial_protocol.md)。

## 数据与评测

```bash
uv run python scripts/generate_data.py
uv run python scripts/enhance_abstracts.py --split-tasks --output-dir data/enhanced_partial
uv run python run_eval.py --split test --model GLM-5.2 --evidence-store structured
uv run python scripts/generate_leaderboard.py
```

## 夜间长程（需 API）

```bash
bash scripts/run_night1.sh
bash scripts/run_night2.sh
```

若密钥不足，见 [docs/experiments_status.md](docs/experiments_status.md)。

## 人类效度

```bash
uv run python scripts/fill_human_eval_outputs.py
# 然后按 docs/human_eval/ANNOTATION_STEPS.md 人工填 labels
uv run python scripts/calibrate_grader.py
uv run python scripts/bootstrap_item_stats.py --results results/test/GLM-5.2/results.json
```

## 文档

- [TASK_SPEC.md](docs/TASK_SPEC.md)
- [docs/grader_adversarial.md](docs/grader_adversarial.md)
- [paper/draft.md](paper/draft.md) — 英文论文草稿
- [contrib/pawbench/](contrib/pawbench/)

## License

MIT

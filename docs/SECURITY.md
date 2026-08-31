# Security

## Nightly Token Budget

- **额度**：每晚 GMT+8 21:00–09:00，**100M tokens**（双向统计）
- **账本**：`results/token_ledger.json`（自动记录每次 API 调用）
- **查看**：`python scripts/token_status.py`
- **保护机制**：
  - `RHB_TOKEN_ENFORCE=1`：超预算自动停止
  - `rhb/eval_lock.py`：禁止并行 eval（防重复烧 token）
  - `nightly_polish.py` 默认保守：enhance≤4、eval≤9题、单模型、`RHB_FAST=1`

```bash
# 夜间任务（仅在 21:00-09:00 执行）
bash scripts/run_nightly.sh

# 手动查看额度
python scripts/token_status.py
```

## Secrets

- **Never commit** `.env` — it is gitignored
- Use `.env.example` as the only committed template
- API keys stay local; do not upload to HuggingFace, public GitHub, or logs

## Repository

- GitHub repo must remain **private** until you explicitly open-source
- `results/` and `data/enhanced/` traces may contain model outputs — also gitignored by default

## Nightly runs

`scripts/nightly_polish.py` only runs during GMT+8 21:00–09:00 unless `--force` is passed.

```bash
# crontab example (21:05 daily, GMT+8)
5 21 * * * cd /path/to/ResearchHarness-Bench && .venv/bin/python scripts/nightly_polish.py >> results/nightly.log 2>&1
```

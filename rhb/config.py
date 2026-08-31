"""Load local environment; never log or persist secrets."""

from __future__ import annotations

import os
from pathlib import Path


def load_dotenv(path: str | Path | None = None) -> None:
    env_path = Path(path) if path else Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def get_llm_client_config() -> dict[str, str]:
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("RHB_API_KEY", "")
    base_url = os.getenv("OPENAI_BASE_URL") or os.getenv("RHB_BASE_URL", "")
    model = os.getenv("RHB_MODEL", "GLM-5.2")
    return {"api_key": api_key, "base_url": base_url, "model": model}

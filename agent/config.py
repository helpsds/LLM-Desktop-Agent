"""Runtime configuration for RemoteDesk-Agent."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _load_dotenv(path: str | Path = ".env") -> None:
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _bool_env(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AppConfig:
    openai_base_url: str
    openai_api_key: str
    openai_model: str
    audit_log_path: str
    allow_high_risk_without_confirmation: bool
    allow_critical_without_confirmation: bool


def load_config() -> AppConfig:
    _load_dotenv()
    return AppConfig(
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com/v1"),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_model=os.getenv("OPENAI_MODEL", "deepseek-chat"),
        audit_log_path=os.getenv("AUDIT_LOG_PATH", "logs/audit.jsonl"),
        allow_high_risk_without_confirmation=_bool_env("ALLOW_HIGH_RISK_WITHOUT_CONFIRMATION"),
        allow_critical_without_confirmation=_bool_env("ALLOW_CRITICAL_WITHOUT_CONFIRMATION"),
    )


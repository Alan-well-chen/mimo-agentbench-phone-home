from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict

import yaml
from pydantic import BaseModel, Field


_ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)(?::-(.*?))?\}")


def _expand_env(value: Any) -> Any:
    if isinstance(value, str):
        def replace(match: re.Match[str]) -> str:
            key = match.group(1)
            default = match.group(2)
            return os.environ.get(key, default or "")
        return _ENV_PATTERN.sub(replace, value)
    if isinstance(value, list):
        return [_expand_env(v) for v in value]
    if isinstance(value, dict):
        return {k: _expand_env(v) for k, v in value.items()}
    return value


class LLMConfig(BaseModel):
    base_url: str = ""
    api_key: str = ""
    model: str = "mimo-agent"
    timeout_seconds: int = 120
    temperature: float = 0.2
    max_tokens: int = 2048


class BenchmarkConfig(BaseModel):
    max_repair_rounds: int = 2
    stop_on_pass: bool = True
    save_trace: bool = True


class RuntimeConfig(BaseModel):
    locale: str = "zh-CN"
    timezone: str = "Asia/Shanghai"


class AppConfig(BaseModel):
    llm: LLMConfig = Field(default_factory=LLMConfig)
    benchmark: BenchmarkConfig = Field(default_factory=BenchmarkConfig)
    runtime: RuntimeConfig = Field(default_factory=RuntimeConfig)


def load_config(path: str | Path | None = None) -> AppConfig:
    if path is None:
        path = Path("configs/default.yaml")
    path = Path(path)
    if not path.exists():
        return AppConfig()
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    expanded = _expand_env(raw)
    return AppConfig.model_validate(expanded)

# Field(gt=0): um FORGE_TOOLS__MAX_BYTES=0 derruba o processo já no startup, em vez de virar um bug
# silencioso de truncamento no meio de uma sessão.

# sessions_dir como property: é derivado de state_dir. Mudar uma única variável move todo o estado do agente.


"""Typed configuration, read once from the environment and ``.env``.

Settings are grouped by concern. A nested field is set from the env with a double
underscore: ``FORGE_TOOLS__TIMEOUT_S=30`` sets ``settings.tools.timeout_s``.
Precedence, highest first: constructor kwargs, process env, ``.env``, defaults.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class ToolLimits(BaseModel):
    """Caps that keep a single tool call from flooding the context window."""

    timeout_s: float = Field(120.0, gt=0)
    max_lines: int = Field(2000, gt=0)
    max_bytes: int = Field(50_000, gt=0)


class MemoryLimits(BaseModel):
    """Caps on instruction and memory files injected into the prompt."""

    max_lines: int = Field(200, gt=0)
    max_bytes: int = Field(25_000, gt=0)


class LLMSettings(BaseModel):
    """Which model answers, and the key to reach it (OpenRouter for now)."""

    model: str = "openrouter/free"
    api_key: SecretStr = SecretStr("")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="FORGE_",
        env_nested_delimiter="__",
        env_file=".env",
        extra="ignore",
    )

    state_dir: Path = Path(".forge")
    llm: LLMSettings = LLMSettings()
    tools: ToolLimits = ToolLimits()
    memory: MemoryLimits = MemoryLimits()

    @property
    def sessions_dir(self) -> Path:
        return self.state_dir / "sessions"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Build settings on first use and reuse them. Tests call ``get_settings.cache_clear()``."""
    return Settings()

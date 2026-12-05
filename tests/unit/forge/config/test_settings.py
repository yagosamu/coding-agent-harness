from pathlib import Path

import pytest
from pydantic import ValidationError

from forge.config import Settings, get_settings


def test_defaults():
    s = Settings(_env_file=None)
    assert s.state_dir == Path(".forge")
    assert s.sessions_dir == Path(".forge/sessions")
    assert s.tools.max_lines == 2000
    assert s.memory.max_bytes == 25_000


def test_nested_field_from_env(monkeypatch):
    monkeypatch.setenv("FORGE_TOOLS__TIMEOUT_S", "30")
    assert Settings(_env_file=None).tools.timeout_s == 30.0


def test_dotenv_is_read(tmp_path):
    env = tmp_path / ".env"
    env.write_text("FORGE_MEMORY__MAX_LINES=42\n", encoding="utf-8")
    assert Settings(_env_file=env).memory.max_lines == 42


def test_process_env_beats_dotenv(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("FORGE_MEMORY__MAX_LINES=42\n", encoding="utf-8")
    monkeypatch.setenv("FORGE_MEMORY__MAX_LINES", "7")
    assert Settings(_env_file=env).memory.max_lines == 7


def test_invalid_limit_is_rejected(monkeypatch):
    monkeypatch.setenv("FORGE_TOOLS__MAX_BYTES", "0")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_get_settings_is_cached():
    assert get_settings() is get_settings()

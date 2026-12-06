# O conftest com autouse é o que torna o get_settings() com cache seguro de testar.
# Cada teste começa sem nenhuma variável FORGE_* e com o cache vazio.

import os

import pytest
from pydantic_ai import models

from forge.config import get_settings

# A test that forgets to inject a fake model fails instead of calling a real provider.
models.ALLOW_MODEL_REQUESTS = False


@pytest.fixture(autouse=True)
def _fresh_settings(monkeypatch, tmp_path):
    """Every test starts in an empty temp dir (so your real .env is never read),
    with no FORGE_* env vars and an empty settings cache."""
    monkeypatch.chdir(tmp_path)
    for key in [k for k in os.environ if k.startswith("FORGE_")]:
        monkeypatch.delenv(key)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()

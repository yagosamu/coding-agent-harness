# O conftest com autouse é o que torna o get_settings() com cache seguro de testar.
# Cada teste começa sem nenhuma variável FORGE_* e com o cache vazio.

import os

import pytest

from forge.config import get_settings


@pytest.fixture(autouse=True)
def _fresh_settings(monkeypatch):
    """Every test starts with no FORGE_* env vars and an empty settings cache."""
    for key in [k for k in os.environ if k.startswith("FORGE_")]:
        monkeypatch.delenv(key)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()

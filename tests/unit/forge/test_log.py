import logging

from forge.log import setup_logging


def _ours(root: logging.Logger) -> list[logging.Handler]:
    return [h for h in root.handlers if getattr(h, "_forge_handler", False)]


def test_level_from_env(monkeypatch):
    monkeypatch.setenv("FORGE_LOG_LEVEL", "info")
    setup_logging()
    assert logging.getLogger().level == logging.INFO


def test_explicit_level_wins(monkeypatch):
    monkeypatch.setenv("FORGE_LOG_LEVEL", "INFO")
    setup_logging("DEBUG")
    assert logging.getLogger().level == logging.DEBUG


def test_handler_installed_once():
    setup_logging()
    setup_logging()
    assert len(_ours(logging.getLogger())) == 1

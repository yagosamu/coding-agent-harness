import pytest
from click.testing import CliRunner
from pydantic_ai.models.test import TestModel

from forge import __version__, cli
from forge.agent import build_agent


@pytest.fixture
def fake_agent(monkeypatch):
    monkeypatch.setattr(
        cli, "_make_agent", lambda: build_agent(TestModel(call_tools=[], custom_output_text="done"))
    )


def test_version():
    result = CliRunner().invoke(cli.main, ["--version"])
    assert __version__ in result.output


def test_run_without_key_exits_1():
    result = CliRunner().invoke(cli.main, ["run", "list files"])
    assert result.exit_code == 1
    assert "FORGE_LLM__API_KEY" in result.output


def test_run_prints_answer(fake_agent):
    result = CliRunner().invoke(cli.main, ["run", "list files"])
    assert result.exit_code == 0
    assert "done" in result.output


def test_chat_answers_then_quits_on_empty_line(fake_agent):
    result = CliRunner().invoke(cli.main, ["chat"], input="hi\n\n")
    assert result.exit_code == 0
    assert "forge> done" in result.output

from click.testing import CliRunner

from forge import __version__
from forge.cli import main


def test_no_subcommand_starts_chat():
    result = CliRunner().invoke(main, [])
    assert result.exit_code == 0
    assert "forge chat" in result.output


def test_chat_accepts_resume():
    assert CliRunner().invoke(main, ["chat", "--resume", "latest"]).exit_code == 0


def test_run_is_not_ready_yet():
    result = CliRunner().invoke(main, ["run", "list files"])
    assert result.exit_code == 2


def test_version():
    result = CliRunner().invoke(main, ["--version"])
    assert __version__ in result.output

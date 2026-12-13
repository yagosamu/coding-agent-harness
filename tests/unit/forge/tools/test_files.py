from pathlib import Path

import pytest
from pydantic_ai import ModelRetry, RunContext
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import RunUsage

from forge.agent import AgentDeps
from forge.tools import glob, grep, read


@pytest.fixture
def ctx(tmp_path: Path) -> RunContext[AgentDeps]:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "app.py").write_text(
        "import os\n\ndef main():\n    pass\n", encoding="utf-8"
    )
    (tmp_path / "README.md").write_text("# demo\n", encoding="utf-8")
    return RunContext(deps=AgentDeps(cwd=tmp_path), model=TestModel(), usage=RunUsage())


def test_read_numbers_lines(ctx):
    out = read(ctx, "src/app.py")
    assert out.splitlines()[0] == "     1\timport os"
    assert "     3\tdef main():" in out


def test_read_window(ctx):
    assert read(ctx, "src/app.py", offset=3, limit=1) == "     3\tdef main():"


def test_read_missing_file_asks_model_to_retry(ctx):
    with pytest.raises(ModelRetry, match="does not exist"):
        read(ctx, "nope.py")


def test_read_directory_points_to_glob(ctx):
    with pytest.raises(ModelRetry, match="glob"):
        read(ctx, "src")


def test_read_offset_past_end(ctx):
    with pytest.raises(ModelRetry, match="offset"):
        read(ctx, "src/app.py", offset=99)


def test_glob_lists_relative_paths(ctx):
    assert glob(ctx, "**/*.py") == "src/app.py"
    assert glob(ctx, "*.md") == "README.md"


def test_glob_no_match_asks_model_to_retry(ctx):
    with pytest.raises(ModelRetry):
        glob(ctx, "**/*.rs")


def test_grep_reports_path_and_line(ctx):
    assert grep(ctx, r"def \w+") == "src/app.py:3: def main():"


def test_grep_include_limits_files(ctx):
    assert grep(ctx, "demo", include="**/*.py") == "No matches for 'demo'."


def test_grep_bad_regex_asks_model_to_retry(ctx):
    with pytest.raises(ModelRetry, match="Invalid regular expression"):
        grep(ctx, "(")


# As ferramentas são funções comuns, então dá para chamá-las direto num teste.
# Basta montar um RunContext à mão, sem agente e sem modelo.

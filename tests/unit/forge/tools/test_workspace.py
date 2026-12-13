import pytest
from pydantic_ai import ModelRetry

from forge.tools.workspace import Workspace


def test_resolves_relative_path_inside(tmp_path):
    (tmp_path / "a.txt").write_text("x", encoding="utf-8")
    assert Workspace(tmp_path).resolve("a.txt") == (tmp_path / "a.txt").resolve()


@pytest.mark.parametrize("raw", ["../outside.txt", "/etc/passwd", "sub/../../x"])
def test_refuses_paths_that_escape(tmp_path, raw):
    with pytest.raises(ModelRetry, match="outside the working directory"):
        Workspace(tmp_path).resolve(raw)


def test_symlink_pointing_outside_is_refused(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.txt").write_text("s", encoding="utf-8")
    root = tmp_path / "root"
    root.mkdir()
    try:
        (root / "link").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks not permitted here")
    ws = Workspace(root)
    with pytest.raises(ModelRetry):
        ws.resolve("link/secret.txt")
    assert list(ws.files("**/*.txt")) == []


def test_files_skips_hidden_and_ignored_dirs(tmp_path):
    for rel in ["src/a.py", ".venv/lib/b.py", "node_modules/c.py", "src/__pycache__/d.py"]:
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    ws = Workspace(tmp_path)
    assert [ws.relative(p) for p in ws.files("**/*.py")] == ["src/a.py"]


def test_files_refuses_escaping_pattern(tmp_path):
    with pytest.raises(ModelRetry):
        list(Workspace(tmp_path).files("../**/*"))


# Testes que importam do ponto de vista de segurança: cada forma conhecida de escapar do projeto tem o seu.
# Para quem audita, eles são a evidência de que a contenção funciona

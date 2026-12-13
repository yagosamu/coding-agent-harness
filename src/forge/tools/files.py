"""Read-only file tools: read, glob, grep.

The docstrings are part of the product: Pydantic AI sends them to the model as the tool
descriptions, and the ``Args:`` section becomes the description of each parameter.
"""

from __future__ import annotations

import re

from pydantic_ai import ModelRetry, RunContext

from forge.config import get_settings
from forge.deps import AgentDeps
from forge.tools.output import clip
from forge.tools.workspace import Workspace

MAX_LINE_CHARS = 500


def read(ctx: RunContext[AgentDeps], path: str, offset: int = 1, limit: int | None = None) -> str:
    """Read a text file. Lines come back numbered so you can cite and page through them.

    Args:
        path: File path relative to the working directory.
        offset: First line to return, starting at 1.
        limit: Maximum number of lines to return. Omit to read as much as the budget allows.
    """
    workspace = Workspace(ctx.deps.cwd)
    target = workspace.resolve(path)
    if target.is_dir():
        raise ModelRetry(f"{path!r} is a directory. Use glob to list its files.")
    if not target.is_file():
        raise ModelRetry(f"{path!r} does not exist. Use glob to find the right path.")
    try:
        lines = target.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise ModelRetry(f"{path!r} is not a UTF-8 text file.") from exc
    if offset < 1 or (lines and offset > len(lines)):
        raise ModelRetry(f"offset must be between 1 and {len(lines)} for {path!r}.")

    window = lines[offset - 1 :] if limit is None else lines[offset - 1 : offset - 1 + limit]
    numbered = "\n".join(f"{offset + i:>6}\t{line}" for i, line in enumerate(window))
    hint = "Call read again with a larger offset to continue."
    return clip(numbered, get_settings().tools, hint=hint) or f"{path!r} is empty."


def glob(ctx: RunContext[AgentDeps], pattern: str) -> str:
    """List files matching a glob pattern, such as '**/*.py' or 'src/*.toml'.

    Args:
        pattern: Glob pattern relative to the working directory. '**' matches any depth.
    """
    workspace = Workspace(ctx.deps.cwd)
    found = [workspace.relative(p) for p in workspace.files(pattern)]
    if not found:
        raise ModelRetry(f"No files match {pattern!r}. Try a broader pattern.")
    return clip("\n".join(found), get_settings().tools, hint="Use a more specific pattern.")


def grep(ctx: RunContext[AgentDeps], pattern: str, include: str = "**/*") -> str:
    """Search file contents with a regular expression. Returns 'path:line: text' per match.

    Args:
        pattern: Python regular expression to search for.
        include: Glob pattern that limits which files are searched.
    """
    try:
        regex = re.compile(pattern)
    except re.error as exc:
        raise ModelRetry(f"Invalid regular expression {pattern!r}: {exc}") from exc

    workspace = Workspace(ctx.deps.cwd)
    hits: list[str] = []
    for path in workspace.files(include):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue  # binary or unreadable: not searchable text
        rel = workspace.relative(path)
        for number, line in enumerate(text.splitlines(), start=1):
            if regex.search(line):
                hits.append(f"{rel}:{number}: {line[:MAX_LINE_CHARS]}")
    if not hits:
        return f"No matches for {pattern!r}."
    return clip("\n".join(hits), get_settings().tools, hint="Narrow the pattern or include.")


# Linhas numeradas no read: o formato      3\tdef main(): permite ao modelo citar "linha 3" e pedir offset=3.
# Na etapa 2.3, o edit vai se apoiar nisso.

# grep sem resultado devolve texto, não ModelRetry: "não achei" é uma resposta válida.
# Já o glob sem resultado pede nova tentativa, porque quase sempre o padrão é que está errado.

# MAX_LINE_CHARS: um arquivo minificado pode ter uma linha de 200 KB. Sem esse corte,
# um único resultado do grep estouraria o orçamento.

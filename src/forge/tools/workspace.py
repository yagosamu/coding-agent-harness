"""The working directory the agent may touch, and the rules for staying inside it.

Every file tool resolves paths through here. A path that escapes the workspace (``..``,
an absolute path elsewhere, or a symlink pointing out) is refused with ``ModelRetry``:
the model sees the reason and can try again, and the run does not crash.
"""

from __future__ import annotations

import glob as globlib
from collections.abc import Iterator
from pathlib import Path

from pydantic_ai import ModelRetry

# Directories that are never worth showing the model: generated, vendored or huge.
# Hidden directories (.git, .venv, .forge) are already skipped by the glob below.
IGNORED_DIRS = frozenset({"node_modules", "__pycache__", "dist", "build"})


class Workspace:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def contains(self, path: Path) -> bool:
        resolved = path.resolve()
        return resolved == self.root or self.root in resolved.parents

    def resolve(self, raw: str) -> Path:
        """Turn a model-supplied path into an absolute path inside the workspace."""
        target = (self.root / raw).resolve()
        if not self.contains(target):
            raise ModelRetry(f"{raw!r} is outside the working directory. Use a relative path.")
        return target

    def relative(self, path: Path) -> str:
        return path.resolve().relative_to(self.root).as_posix()

    def files(self, pattern: str) -> Iterator[Path]:
        """Files matching a glob pattern, sorted, without hidden or ignored directories."""
        if Path(pattern).is_absolute() or ".." in Path(pattern).parts:
            raise ModelRetry(f"Pattern {pattern!r} must be relative and stay inside the project.")
        matches = globlib.glob(pattern, root_dir=self.root, recursive=True)  # noqa: PTH207
        for rel in sorted(matches):
            path = self.root / rel
            if path.is_file() and self.contains(path) and not IGNORED_DIRS & set(path.parts):
                yield path

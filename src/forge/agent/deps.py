"""What every agent run carries.

Pydantic AI hands the ``deps`` object to tools and instruction functions as ``ctx.deps``.
Tools read their context from here instead of importing globals, so a test can run the
agent against a temp directory just by building a different ``AgentDeps``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class AgentDeps:
    cwd: Path

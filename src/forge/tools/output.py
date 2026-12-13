"""Keep tool output inside a budget before it reaches the context window.

The cut happens on line boundaries, and the model is told what was dropped and how to
ask for the rest. We do not spill the overflow to a temp file: that file would live
outside the workspace, where the read tool is not allowed to look.
"""

from __future__ import annotations

from forge.config import ToolLimits


def clip(text: str, limits: ToolLimits, *, hint: str) -> str:
    """Return at most ``limits.max_lines`` lines and ``limits.max_bytes`` bytes of ``text``."""
    lines = text.splitlines()
    kept: list[str] = []
    size = 0
    for line in lines[: limits.max_lines]:
        size += len(line.encode("utf-8")) + 1
        if size > limits.max_bytes and kept:
            break
        kept.append(line)
    if len(kept) == len(lines):
        return text
    return "\n".join(kept) + f"\n[truncated: showing {len(kept)} of {len(lines)} lines. {hint}]"


# O and kept garante que pelo menos uma linha sempre passa, mesmo que essa linha sozinha estoure o limite
# de bytes. Para o modelo, receber algo é melhor que receber nada.

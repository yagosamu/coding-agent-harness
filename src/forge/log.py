# Cada chamada pode ajustar o nível, mas o handler só é instalado uma vez. Para saber se ele já existe,
# a função procura o atributo marcador no próprio handler, sem depender de variável global.

"""Process-wide logging setup.

Entrypoints call ``setup_logging()`` before importing the rest of the package, so log
records emitted while modules load already go through our handler. The level comes from
``FORGE_LOG_LEVEL`` in the process env on purpose: reading it through ``forge.config``
would load project code before logging exists.
"""

from __future__ import annotations

import logging
import os

from rich.logging import RichHandler

_MARKER = "_forge_handler"


def setup_logging(level: str | None = None) -> None:
    """Install one Rich handler on the root logger. Safe to call more than once."""
    root = logging.getLogger()
    resolved = (level or os.environ.get("FORGE_LOG_LEVEL", "WARNING")).upper()
    root.setLevel(resolved)
    if any(getattr(h, _MARKER, False) for h in root.handlers):
        return
    handler = RichHandler(rich_tracebacks=True, show_path=False, log_time_format="[%X]")
    setattr(handler, _MARKER, True)
    root.addHandler(handler)

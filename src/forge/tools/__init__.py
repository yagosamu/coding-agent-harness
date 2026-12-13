"""Tools the model can call. Each list here is registered on the agent by the factory."""

from forge.tools.files import glob, grep, read

READ_ONLY_TOOLS = [read, glob, grep]

__all__ = ["READ_ONLY_TOOLS", "glob", "grep", "read"]

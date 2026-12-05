# forge

A terminal coding agent whose harness is built to be observed and evaluated: every
tool call passes a permission gate, every session is a replayable log, and agent
behavior is pinned by a benchmark and a regression suite.

## Status

Skeleton: configuration, logging, CLI (`forge chat`, `forge run`). Agent loop next.

## Development

    make install   # venv + git hooks
    make check     # format, lint, unit tests
    make help      # all targets
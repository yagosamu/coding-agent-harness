# 0001. Harness architecture

**Status:** Accepted
**Date:** 2026-12-05

## Context

A coding agent is a small model loop wrapped in a large harness: tools, permissions,
context management, memory, isolation, and evaluation. The loop is easy; the harness
decides whether the agent is safe, affordable, and measurable.

## Decision

- One headless harness, two entrypoints: `forge chat` (interactive) and
  `forge run "<task>"` (headless, exit code is the contract). Evals drive `run`.
- Every tool call passes a permission gate before it executes.
- Session state lives in `.forge/` as plain files: append-only session logs,
  instruction and memory files. No database until a second need appears.
- Configuration has one reader (`get_settings()`), typed and validated at startup.

## Consequences

- The interactive UI can change without touching the loop or the tools.
- Until sandboxing lands, the permission gate is the only barrier between the model
  and the host shell. This risk is accepted for local development only.
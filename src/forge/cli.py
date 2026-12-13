# run sai com código 2: isso já é um contrato para as evals. Exit diferente de zero significa trial
# que não rodou. Daí em diante, o exit code é parte da interface.

# chat provisório: usa click.prompt e asyncio.run a cada turno. É simples de propósito, porque a
# TUI de verdade chega na etapa 2.5. Linha vazia ou Ctrl-D encerra.

# Erro do modelo: no chat, a sessão continua. No run, o processo sai com código 3.
# No modo interativo alguém pode tentar de novo. No headless, quem decide é o orquestrador.

# Log de uso: o logger.info com requisições e tokens aparece se você rodar com FORGE_LOG_LEVEL=INFO.

"""Command-line entrypoint.

Two ways in, sharing one harness: ``forge chat`` (interactive, the default) and
``forge run "<task>"`` (headless, one task then exit). Headless is what evals drive.

Exit codes are part of the interface: 0 done, 1 configuration error, 3 model/provider error.
"""

from __future__ import annotations

from forge.log import setup_logging

setup_logging()

import asyncio  # noqa: E402
import logging  # noqa: E402
from pathlib import Path  # noqa: E402

import click  # noqa: E402
import pydantic_ai  # noqa: E402
from pydantic_ai.exceptions import AgentRunError, ModelAPIError  # noqa: E402
from pydantic_ai.messages import ModelMessage  # noqa: E402

from forge import __version__  # noqa: E402
from forge.agent import AgentDeps, ConfigError, build_agent, build_model, run_turn  # noqa: E402
from forge.config import get_settings  # noqa: E402

logger = logging.getLogger(__name__)
# forge owns its terminal output: hide Pydantic AI's first-run banner.
pydantic_ai.BANNER_ENABLED = False

EXIT_CONFIG = 1
EXIT_MODEL = 3


def _print_chunk(text: str) -> None:
    click.echo(text, nl=False)


def _print_tool_call(name: str, args: dict[str, object]) -> None:
    # Progress goes to stderr: stdout stays the answer only, so a script can capture it.
    shown = ", ".join(f"{k}={v!r}" for k, v in args.items())
    click.secho(f"\n  -> {name}({shown})", fg="bright_black", err=True)


def _make_agent():
    try:
        return build_agent(build_model(get_settings().llm))
    except ConfigError as exc:
        click.echo(f"forge: {exc}", err=True)
        raise SystemExit(EXIT_CONFIG) from exc


@click.group(invoke_without_command=True)
@click.version_option(__version__, prog_name="forge")
@click.pass_context
def main(ctx: click.Context) -> None:
    """forge: a coding agent for your terminal."""
    if ctx.invoked_subcommand is None:
        ctx.invoke(chat)


@main.command()
@click.option("--resume", "resume", default=None, help="Session id to resume, or 'latest'.")
def chat(resume: str | None) -> None:
    """Start an interactive session. Empty line or Ctrl-D to quit."""
    logger.debug("chat requested (resume=%s)", resume)
    agent = _make_agent()
    deps = AgentDeps(cwd=Path.cwd())
    history: list[ModelMessage] = []
    while True:
        try:
            prompt = click.prompt("you", prompt_suffix="> ", default="", show_default=False)
        except (EOFError, click.Abort):
            break
        if not prompt.strip():
            break
        click.echo("forge> ", nl=False)
        try:
            result = asyncio.run(
                run_turn(
                    agent,
                    prompt,
                    deps=deps,
                    history=history,
                    on_text=_print_chunk,
                    on_tool_call=_print_tool_call,
                )
            )
        except (ModelAPIError, AgentRunError) as exc:
            click.echo(f"\nforge: model error: {exc}", err=True)
            continue
        history = result.messages
        click.echo()


@main.command()
@click.argument("task")
def run(task: str) -> None:
    """Run one task headless and exit."""
    agent = _make_agent()
    deps = AgentDeps(cwd=Path.cwd())
    try:
        result = asyncio.run(
            run_turn(agent, task, deps=deps, on_text=_print_chunk, on_tool_call=_print_tool_call)
        )
    except (ModelAPIError, AgentRunError) as exc:
        click.echo(f"\nforge: model error: {exc}", err=True)
        raise SystemExit(EXIT_MODEL) from exc
    click.echo()
    logger.info(
        "run done: model=%s, %d requests, %d tokens",
        result.model_name,
        result.usage.requests,
        result.usage.total_tokens,
    )

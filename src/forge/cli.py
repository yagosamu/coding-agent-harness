# run sai com código 2: isso já é um contrato para as evals. Exit diferente de zero significa trial
# que não rodou. Daí em diante, o exit code é parte da interface.

"""Command-line entrypoint.

Two ways in, sharing one harness: ``forge chat`` (interactive, the default) and
``forge run "<task>"`` (headless, one task then exit). Headless is what evals drive.
"""

from __future__ import annotations

from forge.log import setup_logging

setup_logging()

import logging  # noqa: E402

import click  # noqa: E402

from forge import __version__  # noqa: E402

logger = logging.getLogger(__name__)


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
    """Start an interactive session."""
    logger.debug("chat requested (resume=%s)", resume)
    click.echo("forge chat: not implemented yet (agent loop lands next).")


@main.command()
@click.argument("task")
def run(task: str) -> None:
    """Run one task headless and exit."""
    logger.debug("run requested: %s", task)
    click.echo("forge run: not implemented yet (agent loop lands next).")
    raise SystemExit(2)

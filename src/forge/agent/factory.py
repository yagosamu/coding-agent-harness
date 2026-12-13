# build_model separado de build_agent: o build_agent recebe qualquer Model. Em produção vem o OpenRouter,
# nos testes vem o TestModel, e nas evals da lição 7 pode vir outro modelo para comparação.
# Essa separação é o ponto de troca de provedor.

# Chave passada explicitamente: o OpenRouterProvider também lê a chave do ambiente por conta própria.
# Passando o valor explicitamente, o get_settings() continua sendo o único leitor de configuração.

# @agent.instructions: a função roda a cada execução e recebe o deps. É assim que informação dinâmica
# entra no prompt de sistema. Na etapa 2.4, o AGENTS.md e o MEMORY.md entram por esse mesmo mecanismo.

"""Builds the model and the agent. The only module that knows which provider we use.

Swapping providers later means changing ``build_model()`` and nothing else: the loop,
the tools and the CLI only ever see a ``pydantic_ai.Agent``.
"""

from __future__ import annotations

from pydantic_ai import Agent, RunContext
from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

from forge.config import LLMSettings
from forge.deps import AgentDeps
from forge.tools import READ_ONLY_TOOLS

SYSTEM_PROMPT = (
    "You are forge, a coding agent running in the user's terminal. Be concise and precise. "
    "Never invent file contents or command output you have not seen: look first with your "
    "tools (glob to find files, grep to search, read to open). If you lack a tool for "
    "something, say so plainly."
)

# O prompt agora diz quando usar cada ferramenta. Modelos menores, como os do openrouter/free,
# seguem bem mais essa orientação explícita.


class ConfigError(Exception):
    """Configuration is missing or wrong; the message tells the user how to fix it."""


def build_model(llm: LLMSettings) -> Model:
    key = llm.api_key.get_secret_value()
    if not key:
        raise ConfigError("Set FORGE_LLM__API_KEY in .env (an OpenRouter key).")
    return OpenAIChatModel(llm.model, provider=OpenRouterProvider(api_key=key))


def build_agent(model: Model) -> Agent[AgentDeps, str]:
    agent = Agent(
        model,
        name="forge",
        deps_type=AgentDeps,
        instructions=SYSTEM_PROMPT,
        tools=READ_ONLY_TOOLS,
        retries={"tools": 3, "output": 3},
    )

    @agent.instructions
    def working_directory(ctx: RunContext[AgentDeps]) -> str:
        return f"The working directory is {ctx.deps.cwd}."

    return agent

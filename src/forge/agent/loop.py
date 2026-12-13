# O loop do agente é isto. O async for node in run é o ReAct: o modelo pede, as ferramentas respondem,
# e o ciclo se repete até o modelo devolver texto. Hoje não há ferramentas, então cada turno faz
# uma única requisição.

# node.stream(...) entrega a resposta em pedaços. O PartStartEvent traz o primeiro pedaço de
# texto e os PartDeltaEvent trazem os seguintes. O _text_of ignora o resto, como as partes de
# chamada de ferramenta.

# on_text como callback: o loop não sabe onde o texto vai parar (terminal, arquivo ou teste).
# Essa é a mesma separação entre interface e núcleo que a lição 1 defendeu.

# run.all_messages() devolve o histórico anterior mais o turno atual. É isso que você passa como
# history no turno seguinte.

"""One turn of the agent loop: user prompt in, streamed answer out, history carried over.

We drive ``agent.iter()`` instead of ``agent.run()``. ``run()`` hides the steps; ``iter()``
hands us every node of the run (model request, tool calls, end), which is where streaming,
approvals and steering will hook in.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from pydantic_ai import Agent
from pydantic_ai.messages import (
    FunctionToolCallEvent,
    ModelMessage,
    ModelResponse,
    PartDeltaEvent,
    PartStartEvent,
    TextPart,
    TextPartDelta,
)
from pydantic_ai.usage import RunUsage

from forge.deps import AgentDeps

OnText = Callable[[str], None]

OnToolCall = Callable[[str, dict[str, object]], None]


@dataclass(frozen=True, slots=True)
class TurnResult:
    output: str
    messages: list[ModelMessage]
    usage: RunUsage
    model_name: str | None


async def run_turn(
    agent: Agent[AgentDeps, str],
    prompt: str,
    *,
    deps: AgentDeps,
    history: Sequence[ModelMessage] = (),
    on_text: OnText = lambda _text: None,
    on_tool_call: OnToolCall = lambda _name, _args: None,
) -> TurnResult:
    """Run the agent until it answers.

    The run alternates two kinds of node: a model request (we stream its text through
    ``on_text``) and a tool-call step (we report each call through ``on_tool_call``).
    """
    async with agent.iter(prompt, deps=deps, message_history=list(history)) as run:
        async for node in run:
            if Agent.is_model_request_node(node):
                async with node.stream(run.ctx) as stream:
                    async for event in stream:
                        text = _text_of(event)
                        if text:
                            on_text(text)
            elif Agent.is_call_tools_node(node):
                async with node.stream(run.ctx) as stream:
                    async for event in stream:
                        if isinstance(event, FunctionToolCallEvent):
                            on_tool_call(event.part.tool_name, event.part.args_as_dict())
    assert run.result is not None
    messages = run.all_messages()
    return TurnResult(
        output=run.result.output,
        messages=messages,
        usage=run.usage,
        model_name=_answered_by(messages),
    )


# is_model_request_node: o modelo está escrevendo, e o texto vai para o on_text.
# is_call_tools_node: o modelo pediu ferramentas. O Pydantic AI as executa durante o stream,
# e cada FunctionToolCallEvent avisa qual ferramenta foi chamada e com quais argumentos.

# O ciclo se repete até o modelo responder só com texto. É o ReAct funcionando.


def _answered_by(messages: list[ModelMessage]) -> str | None:
    """The model that wrote the last response. A router like openrouter/free picks one per call."""
    for message in reversed(messages):
        if isinstance(message, ModelResponse):
            return message.model_name
    return None


def _text_of(event: object) -> str | None:
    if isinstance(event, PartStartEvent) and isinstance(event.part, TextPart):
        return event.part.content
    if isinstance(event, PartDeltaEvent) and isinstance(event.delta, TextPartDelta):
        return event.delta.content_delta
    return None

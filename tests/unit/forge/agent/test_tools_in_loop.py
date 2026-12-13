from collections.abc import AsyncIterator

from pydantic_ai.messages import ModelMessage, ToolReturnPart
from pydantic_ai.models.function import AgentInfo, DeltaToolCall, DeltaToolCalls, FunctionModel

from forge.agent import AgentDeps, build_agent, run_turn


async def scripted(
    messages: list[ModelMessage], info: AgentInfo
) -> AsyncIterator[str | DeltaToolCalls]:
    """A fake streaming model with a script: first ask for glob, then answer with the result."""
    returns = [p for m in messages for p in m.parts if isinstance(p, ToolReturnPart)]
    if not returns:
        yield {0: DeltaToolCall(name="glob", json_args='{"pattern": "*.txt"}')}
    else:
        yield f"found: {returns[-1].content}"


async def test_agent_calls_a_tool_and_uses_the_result(tmp_path):
    (tmp_path / "notes.txt").write_text("hello\n", encoding="utf-8")
    agent = build_agent(FunctionModel(stream_function=scripted))
    calls: list[tuple[str, dict[str, object]]] = []
    result = await run_turn(
        agent,
        "what files are here?",
        deps=AgentDeps(cwd=tmp_path),
        on_tool_call=lambda name, args: calls.append((name, args)),
    )
    assert calls == [("glob", {"pattern": "*.txt"})]
    assert result.output == "found: notes.txt"
    assert result.usage.requests == 2


# Este teste prova o ReAct completo sem rede. O FunctionModel é um modelo falso com roteiro fixo.
# Na primeira requisição ele pede glob. Na segunda, encontra o resultado da ferramenta no
# histórico e responde com ele. As três asserções confirmam que a ferramenta foi chamada, que o
# resultado voltou para o modelo e que houve duas requisições.

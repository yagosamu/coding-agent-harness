from pydantic_ai.models.test import TestModel

from forge.agent import AgentDeps, build_agent, run_turn


async def test_streams_text_and_returns_output(tmp_path):
    agent = build_agent(TestModel(call_tools=[], custom_output_text="hello from forge"))
    chunks: list[str] = []
    result = await run_turn(agent, "hi", deps=AgentDeps(cwd=tmp_path), on_text=chunks.append)
    assert result.output == "hello from forge"
    assert "".join(chunks) == "hello from forge"
    assert result.usage.requests == 1
    assert result.model_name == "test"


async def test_history_carries_across_turns(tmp_path):
    agent = build_agent(TestModel(call_tools=[]))
    deps = AgentDeps(cwd=tmp_path)
    first = await run_turn(agent, "one", deps=deps)
    second = await run_turn(agent, "two", deps=deps, history=first.messages)
    assert len(second.messages) == len(first.messages) + 2

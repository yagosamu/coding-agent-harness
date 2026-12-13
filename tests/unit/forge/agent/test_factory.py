import pytest
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.models.test import TestModel

from forge.agent import AgentDeps, ConfigError, build_agent, build_model
from forge.config import LLMSettings


def test_missing_key_is_a_config_error():
    with pytest.raises(ConfigError, match="FORGE_LLM__API_KEY"):
        build_model(LLMSettings())


def test_builds_openrouter_chat_model():
    model = build_model(LLMSettings(api_key="sk-or-test", model="some/model"))
    assert isinstance(model, OpenAIChatModel)
    assert model.model_name == "some/model"


async def test_instructions_include_working_directory(tmp_path):
    agent = build_agent(TestModel(call_tools=[]))
    result = await agent.run("hi", deps=AgentDeps(cwd=tmp_path))
    request = result.all_messages()[0]
    assert str(tmp_path) in (request.instructions or "")

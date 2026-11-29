
import pytest

from app.agents.research_agent import ResearchAgent
from app.openrouter_client import OpenRouterClient
from app.mcp_servers.python_server import mcp


@pytest.mark.anyio
async def test_research_agent_with_openrouter():
    llm = OpenRouterClient()

    agent = ResearchAgent(
        llm=llm,
        mcp_server=mcp,
    )

    response = await agent.run(
        "In two sentences, explain why operating margin "
        "is useful when analysing a company's profitability."
    )

    assert isinstance(response, str)
    assert len(response) > 0

    history = agent.trajectory.get_history()

    assert len(history) >= 2
    assert history[0]["step_type"] == "user_task"
    assert history[-1]["step_type"] == "final_answer"

    print("\nAgent response:", response)

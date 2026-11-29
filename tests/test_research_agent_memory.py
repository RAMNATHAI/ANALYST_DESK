
import json

import pytest

from app.agents.research_agent import ResearchAgent
from app.mcp_servers.python_server import mcp


class FakeLLM:
    """Provides predictable structured responses without API calls."""

    def __init__(self):
        self.last_prompt = None

    def generate_json_response(self, prompt: str) -> str:
        self.last_prompt = prompt

        return json.dumps({
            "action": "final_answer",
            "tool_name": None,
            "arguments": {},
            "answer": "Operating margin measures operating profitability.",
        })


@pytest.mark.anyio
async def test_agent_stores_research_in_memory():
    llm = FakeLLM()
    agent = ResearchAgent(llm, mcp)

    await agent.run("Explain operating margin.")

    memories = agent.memory.search("research_session")

    assert len(memories) == 1
    assert "Explain operating margin." in memories[0].content


@pytest.mark.anyio
async def test_agent_uses_previous_memory():
    llm = FakeLLM()
    agent = ResearchAgent(llm, mcp)

    agent.memory.add(
        "Microsoft's fiscal year ends on June 30.",
        category="company_information",
    )

    await agent.run(
        "Analyse Microsoft's annual financial performance."
    )

    assert (
        "Microsoft's fiscal year ends on June 30."
        in llm.last_prompt
    )

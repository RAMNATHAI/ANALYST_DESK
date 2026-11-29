
from app.agents.research_agent import ResearchAgent


class FakeLLM:
    """Provides predictable responses without API calls."""

    def __init__(self):
        self.last_prompt = None

    def generate_response(self, prompt: str) -> str:
        self.last_prompt = prompt
        return "Operating margin measures operating profitability."


def test_agent_stores_research_in_memory():
    llm = FakeLLM()
    agent = ResearchAgent(llm)

    agent.run("Explain operating margin.")

    memories = agent.memory.search("research_session")

    assert len(memories) == 1
    assert "Explain operating margin." in memories[0].content


def test_agent_uses_previous_memory():
    llm = FakeLLM()
    agent = ResearchAgent(llm)

    agent.memory.add(
        "Microsoft's fiscal year ends on June 30.",
        category="company_information",
    )

    agent.run("Analyse Microsoft's annual financial performance.")

    assert "Microsoft's fiscal year ends on June 30." in llm.last_prompt

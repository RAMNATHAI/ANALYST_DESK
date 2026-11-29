
import json

import pytest

from app.agents.research_agent import ResearchAgent
from app.mcp_servers.python_server import mcp as python_mcp
from app.mcp_servers.edgar_server import mcp as edgar_mcp
from app.mcp_servers.filings_kb_server import mcp as filings_kb_mcp


class FakeLLM:
    """Simulates LLM decisions for offline testing."""

    def __init__(self):
        numerator_fact = {
            "company_cik": "0000789019",
            "concept": "OperatingIncomeLoss",
            "value": "150",
            "unit": "USD",
            "period_start": "2025-07-01",
            "period_end": "2026-06-30",
            "fiscal_year": 2026,
            "accession_number": "0001193125-26-323660",
            "source_fact_id": "operating_income_001",
            "form_type": "10-K",
        }

        revenue_fact = {
            "company_cik": "0000789019",
            "concept": "Revenue",
            "value": "300",
            "unit": "USD",
            "period_start": "2025-07-01",
            "period_end": "2026-06-30",
            "fiscal_year": 2026,
            "accession_number": "0001193125-26-323660",
            "source_fact_id": "revenue_001",
            "form_type": "10-K",
        }

        self.responses = [
            {
                "action": "call_tool",
                "tool_name": "calculate_margin",
                "arguments": {
                    "numerator_fact": numerator_fact,
                    "revenue_fact": revenue_fact,
                    "metric_name": "Operating Margin",
                },
                "answer": None,
            },
            {
                "action": "final_answer",
                "tool_name": None,
                "arguments": {},
                "answer": "The operating margin is 50%.",
            },
        ]

    def generate_json_response(self, prompt: str) -> str:
        return json.dumps(self.responses.pop(0))


@pytest.mark.anyio
async def test_research_agent_executes_mcp_tool():
    agent = ResearchAgent(
        llm=FakeLLM(),
        mcp_server=python_mcp,
    )

    response = await agent.run("Calculate the operating margin.")

    assert response == "The operating margin is 50%."

    history = agent.trajectory.get_history()
    step_types = [step["step_type"] for step in history]

    assert "tool_call" in step_types
    assert "tool_result" in step_types
    assert "final_answer" in step_types

    memories = agent.memory.search("research_session")
    assert len(memories) == 1


@pytest.mark.anyio
async def test_research_agent_discovers_all_three_mcp_servers():
    agent = ResearchAgent(
        llm=FakeLLM(),
        mcp_server=[
            python_mcp,
            edgar_mcp,
            filings_kb_mcp,
        ],
    )

    async with agent.tools as client:
        tools = await client.discover_tools()

    discovered_names = {tool.name for tool in tools}

    expected_names = {
        "calculate_margin",
        "get_company_facts",
        "get_annual_financial_facts",
        "search_filings",
        "index_filing",
    }

    assert expected_names.issubset(discovered_names)

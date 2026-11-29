
import json

import pytest

from app.agents.research_agent import ResearchAgent
from app.mcp_servers.edgar_server import mcp as edgar_mcp
from app.mcp_servers.python_server import mcp as python_mcp


class LiveResearchLLM:
    """Simulates agent decisions while using actual SEC data."""

    def __init__(self):
        self.call_count = 0

    @staticmethod
    def _latest_tool_result(prompt: str):
        """Extract the latest tool result from the agent prompt."""

        result_text = prompt.rsplit("Tool result:\n", 1)[1]
        result_text = result_text.split(
            "\n\nNow decide", 1
        )[0]

        return json.loads(result_text)

    def generate_json_response(self, prompt: str) -> str:
        self.call_count += 1

        # First decision: retrieve actual Microsoft SEC facts.
        if self.call_count == 1:
            return json.dumps({
                "action": "call_tool",
                "tool_name": "get_annual_financial_facts",
                "arguments": {
                    "company_cik": "0000789019",
                    "fiscal_year": 2026,
                },
                "answer": None,
            })

        # Second decision: use the actual SEC facts in Python MCP.
        if self.call_count == 2:
            facts = self._latest_tool_result(prompt)

            operating_income = next(
                fact for fact in facts
                if fact["concept"] == "OperatingIncomeLoss"
            )

            revenue = next(
                fact for fact in facts
                if fact["concept"]
                == "RevenueFromContractWithCustomerExcludingAssessedTax"
            )

            return json.dumps({
                "action": "call_tool",
                "tool_name": "calculate_margin",
                "arguments": {
                    "numerator_fact": operating_income,
                    "revenue_fact": revenue,
                    "metric_name": "Operating Margin",
                },
                "answer": None,
            })

        # Third decision: produce the final evidence-linked answer.
        if self.call_count == 3:
            calculation = self._latest_tool_result(prompt)

            return json.dumps({
                "action": "final_answer",
                "tool_name": None,
                "arguments": {},
                "answer": (
                    f"Microsoft FY2026 operating margin: "
                    f"{calculation['result']}%. "
                    f"Supporting SEC fact IDs: "
                    f"{', '.join(calculation['input_fact_ids'])}."
                ),
            })

        raise RuntimeError("Unexpected additional LLM call.")


@pytest.mark.anyio
async def test_research_agent_sec_to_calculation_workflow():
    llm = LiveResearchLLM()

    agent = ResearchAgent(
        llm=llm,
        mcp_server=[edgar_mcp, python_mcp],
    )

    response = await agent.run(
        "Retrieve Microsoft's FY2026 operating income and revenue "
        "from SEC XBRL data. Calculate its operating margin using "
        "the Python calculation tool. Include the supporting "
        "SEC fact IDs in your answer."
    )

    assert "Microsoft FY2026 operating margin:" in response
    assert "Supporting SEC fact IDs:" in response

    history = agent.trajectory.get_history()

    tool_calls = [
        step["content"]
        for step in history
        if step["step_type"] == "tool_call"
    ]

    assert any(
        "get_annual_financial_facts" in call
        for call in tool_calls
    )

    assert any(
        "calculate_margin" in call
        for call in tool_calls
    )

    assert llm.call_count == 3

    memories = agent.memory.search("research_session")
    assert len(memories) == 1


import asyncio

from app.agents.research_agent import ResearchAgent
from app.openrouter_client import OpenRouterClient
from app.mcp_servers.edgar_server import mcp as edgar_mcp
from app.mcp_servers.python_server import mcp as python_mcp


async def main():
    agent = ResearchAgent(
        llm=OpenRouterClient(),
        mcp_server=[edgar_mcp, python_mcp],
    )

    question = """
Research Microsoft's FY2026 financial performance.

1. Call get_annual_financial_facts for CIK 0000789019
   and fiscal year 2026.
2. Use the complete returned revenue and operating income
   FinancialFact objects as arguments to calculate_margin.
3. Do not recreate, shorten, or omit any fields from these facts.
4. Do not calculate numbers yourself.
5. Include revenue, operating income, operating margin,
   reporting period and both source_fact_id values.
6. Do not invent missing facts.
"""

    print("Running live financial research...")

    try:
        answer = await agent.run(question)
        print("\nAGENT ANSWER:")
        print(answer)

    except Exception as exc:
        print(f"\nWORKFLOW ERROR: {exc}")

    finally:
        print("\nTOOL TRACE:")
        for step in agent.trajectory.get_history():
            print(f"\n{step['step_type']}:")
            print(str(step["content"])[:2500])


if __name__ == "__main__":
    asyncio.run(main())

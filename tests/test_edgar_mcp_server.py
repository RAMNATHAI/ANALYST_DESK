import pytest
from fastmcp import Client

from app.mcp_servers.edgar_server import mcp


@pytest.mark.anyio
async def test_edgar_mcp_tool_discovery():
    async with Client(mcp) as client:
        tools = await client.list_tools()

        tool_names = {tool.name for tool in tools}

        assert "get_company_submissions" in tool_names
        assert "get_company_facts" in tool_names
        assert "get_recent_10k_filings" in tool_names
        assert "get_annual_financial_facts" in tool_names


@pytest.mark.anyio
async def test_edgar_mcp_retrieves_microsoft_financial_facts():
    async with Client(mcp) as client:
        result = await client.call_tool(
            "get_annual_financial_facts",
            {
                "company_cik": "0000789019",
                "fiscal_year": 2026,
            },
        )

        assert not result.is_error

        print("\nSTRUCTURED CONTENT:")
        print(repr(result.structured_content))

        print("\nTEXT CONTENT:")
        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

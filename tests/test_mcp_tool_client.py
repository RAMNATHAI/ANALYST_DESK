
import pytest

from app.agents.mcp_tool_client import MCPToolClient
from app.mcp_servers.python_server import mcp


@pytest.mark.anyio
async def test_mcp_client_discovers_financial_tools():

    async with MCPToolClient(mcp) as client:
        tools = await client.discover_tools()

    tool_names = [tool.name for tool in tools]

    assert "calculate_margin" in tool_names

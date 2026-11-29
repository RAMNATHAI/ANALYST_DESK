
from fastmcp import Client


class MCPToolClient:
    """Manages connections to multiple MCP servers."""

    def __init__(self, servers):
        if not isinstance(servers, (list, tuple)):
            servers = [servers]

        self.servers = servers
        self.clients = []

    async def __aenter__(self):
        try:
            for server in self.servers:
                client = Client(server)
                await client.__aenter__()
                self.clients.append(client)
        except Exception:
            await self.__aexit__(None, None, None)
            raise

        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        for client in reversed(self.clients):
            await client.__aexit__(
                exc_type,
                exc_value,
                traceback,
            )

        self.clients.clear()

    async def discover_tools(self):
        tools = []

        for client in self.clients:
            tools.extend(await client.list_tools())

        return tools

    async def execute_tool(self, tool_name: str, arguments: dict):
        for client in self.clients:
            available_tools = await client.list_tools()

            if any(
                tool.name == tool_name
                for tool in available_tools
            ):
                return await client.call_tool(
                    tool_name,
                    arguments,
                )

        raise ValueError(
            f"Unknown MCP tool: {tool_name}"
        )

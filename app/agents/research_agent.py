
import json

from app.agents.trajectory import Trajectory
from app.agents.memory import AgentMemory
from app.agents.mcp_tool_client import MCPToolClient
from app.models.agent_action import AgentAction


class ResearchAgent:
    """LLM-powered research agent with MCP tool execution."""

    MAX_TOOL_CALLS = 3

    def __init__(self, llm, mcp_server):
        self.llm = llm
        self.memory = AgentMemory()
        self.tools = MCPToolClient(mcp_server)
        self.planner = None
        self.trajectory = Trajectory()

    async def run(self, task: str) -> str:
        """Execute a research task using available MCP tools."""

        self.trajectory.initialize(task)
        self.trajectory.add("user_task", task)

        memories = self.memory.search()

        context = "\n".join(
            entry.content for entry in memories
        )

        async with self.tools as mcp_client:
            available_tools = await mcp_client.discover_tools()

            tool_definitions = [
                {
                    "name": tool.name,
                    "description": tool.description or "",
                    "input_schema": tool.input_schema,
                }
                for tool in available_tools
            ]

            allowed_tools = {
                tool.name for tool in available_tools
            }

            prompt = self._build_prompt(
                task,
                context,
                tool_definitions,
            )

            for step in range(self.MAX_TOOL_CALLS + 1):
                raw_response = self.llm.generate_json_response(prompt)

                action = AgentAction.model_validate_json(
                    raw_response
                )

                self.trajectory.add(
                    "agent_action",
                    raw_response,
                )

                if action.action == "final_answer":
                    if not action.answer:
                        raise ValueError(
                            "The agent returned an empty final answer."
                        )

                    self.trajectory.add(
                        "final_answer",
                        action.answer,
                    )

                    self.memory.add(
                        f"Research task: {task}\n"
                        f"Agent response: {action.answer}",
                        category="research_session",
                    )

                    return action.answer

                if step == self.MAX_TOOL_CALLS:
                    raise RuntimeError(
                        "Maximum MCP tool execution limit reached."
                    )

                if not action.tool_name:
                    raise ValueError(
                        "Tool action must include a tool name."
                    )

                if action.tool_name not in allowed_tools:
                    raise ValueError(
                        f"Unauthorized or unknown tool: "
                        f"{action.tool_name}"
                    )

                self.trajectory.add(
                    "tool_call",
                    f"Executing {action.tool_name}",
                )

                result = await mcp_client.execute_tool(
                    action.tool_name,
                    action.arguments,
                )

                if result.is_error:
                    tool_output = "Tool execution failed: " + str(
                        result.content
                    )
                else:
                    tool_output = "\n".join(
                        item.text
                        for item in result.content
                        if hasattr(item, "text")
                    )

                self.trajectory.add(
                    "tool_result",
                    tool_output,
                )

                prompt = (
                    f"{prompt}\n\n"
                    f"Tool executed: {action.tool_name}\n"
                    f"Tool result:\n{tool_output}\n\n"
                    "Now decide whether another tool is needed "
                    "or return the final answer as JSON."
                )

        raise RuntimeError("Agent execution ended unexpectedly.")

    def _build_prompt(
        self,
        task: str,
        memory_context: str,
        available_tools: list[dict],
    ) -> str:
        """Prepare the research task and available MCP tools."""

        return f"""
You are AnalystDesk, an equity research assistant.

Your task:
{task}

Previous research context:
{memory_context or "No previous context available."}

Available MCP tools:
{json.dumps(available_tools, default=str, indent=2)}

Instructions:
1. Use a tool when a calculation or external operation is required.
2. Never invent tool results or financial facts.
3. Only select tools from the available tool list.
4. Use the exact argument names in the tool schema.
5. After receiving tool results, interpret the evidence.
6. Return a final answer when the task is complete.

Return exactly one JSON object.

For a tool call:
{{
    "action": "call_tool",
    "tool_name": "available_tool_name",
    "arguments": {{}},
    "answer": null
}}

For a final answer:
{{
    "action": "final_answer",
    "tool_name": null,
    "arguments": {{}},
    "answer": "Your research response"
}}
"""

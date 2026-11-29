
from typing import Any, Literal

from pydantic import BaseModel, Field


class AgentAction(BaseModel):
    """Represents a decision made by the research agent."""

    action: Literal["call_tool", "final_answer"]
    tool_name: str | None = None
    arguments: dict[str, Any] = Field(default_factory=dict)
    answer: str | None = None

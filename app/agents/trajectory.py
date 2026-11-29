
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class TrajectoryStep(BaseModel):
    """Records one step in an agent's execution."""

    step_number: int = Field(ge=1)
    step_type: str = Field(min_length=1)
    content: str
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class Trajectory:
    """Maintains the execution history of a research agent."""

    def __init__(self):
        self.task: str | None = None
        self.steps: list[TrajectoryStep] = []

    def initialize(self, task: str) -> None:
        """Start recording a new task."""
        self.task = task
        self.steps = []

    def add(self, step_type: str, content: str) -> None:
        """Record a new execution step."""
        step = TrajectoryStep(
            step_number=len(self.steps) + 1,
            step_type=step_type,
            content=content,
        )
        self.steps.append(step)

    def get_history(self) -> list[dict[str, Any]]:
        """Return the execution history."""
        return [
            step.model_dump(mode="json")
            for step in self.steps
        ]

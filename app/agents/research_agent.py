
from app.agents.trajectory import Trajectory


class ResearchAgent:
    """Core agent for AnalystDesk research tasks."""

    def __init__(self, llm):
        self.llm = llm
        self.memory = None
        self.tools = None
        self.planner = None
        self.trajectory = Trajectory()

    def run(self, task: str) -> str:
        """Run the agent on a research task."""

        self.trajectory.initialize(task)
        return self._step(task)

    def _step(self, task: str) -> str:
        """Send the task to the LLM and record its response."""

        self.trajectory.add("user_task", task)

        response = self.llm.generate_response(task)

        self.trajectory.add("llm_response", response)

        return response

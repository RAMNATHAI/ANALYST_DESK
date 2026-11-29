
from app.agents.trajectory import Trajectory
from app.agents.memory import AgentMemory


class ResearchAgent:
    """Core agent for AnalystDesk research tasks."""

    def __init__(self, llm):
        self.llm = llm
        self.memory = AgentMemory()
        self.tools = None
        self.planner = None
        self.trajectory = Trajectory()

    def run(self, task: str) -> str:
        """Run the agent using available memory."""

        self.trajectory.initialize(task)

        return self._step(task)

    def _step(self, task: str) -> str:
        """Retrieve memory, generate a response and record it."""

        self.trajectory.add("user_task", task)

        memories = self.memory.search()

        context = "\n".join(
            entry.content for entry in memories
        )

        prompt = task

        if context:
            prompt = (
                f"Relevant previous research context:\n{context}\n\n"
                f"Current research task:\n{task}"
            )

        response = self.llm.generate_response(prompt)

        self.trajectory.add("llm_response", response)

        self.memory.add(
            f"Research task: {task}\nAgent response: {response}",
            category="research_session",
        )

        return response

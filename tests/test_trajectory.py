
from app.agents.trajectory import Trajectory


def test_trajectory_records_steps():
    trajectory = Trajectory()

    trajectory.initialize(
        "Analyse Microsoft's financial performance"
    )

    trajectory.add(
        "reasoning",
        "Identify required financial metrics."
    )

    trajectory.add(
        "llm_response",
        "Revenue increased year over year."
    )

    history = trajectory.get_history()

    assert trajectory.task == (
        "Analyse Microsoft's financial performance"
    )
    assert len(history) == 2
    assert history[0]["step_number"] == 1
    assert history[1]["step_type"] == "llm_response"
    assert history[0]["timestamp"] is not None

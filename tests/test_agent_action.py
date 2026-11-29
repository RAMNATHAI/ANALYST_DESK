
from app.models.agent_action import AgentAction


def test_agent_action_tool_call():
    action = AgentAction(
        action="call_tool",
        tool_name="calculate_margin",
        arguments={"numerator_value": "150"},
    )

    assert action.action == "call_tool"
    assert action.tool_name == "calculate_margin"


def test_agent_action_final_answer():
    action = AgentAction(
        action="final_answer",
        answer="Operating margin is 50%.",
    )

    assert action.action == "final_answer"
    assert action.answer == "Operating margin is 50%."


from app.agents.memory import AgentMemory


def test_memory_stores_and_retrieves_entries():
    memory = AgentMemory()

    memory.add(
        "Microsoft revenue increased.",
        category="financial_research",
    )

    results = memory.search()

    assert len(results) == 1
    assert results[0].content == "Microsoft revenue increased."


def test_memory_filters_by_category():
    memory = AgentMemory()

    memory.add("Revenue increased.", "financial_research")
    memory.add("Analyst prefers concise notes.", "preference")

    results = memory.search("preference")

    assert len(results) == 1
    assert results[0].content == "Analyst prefers concise notes."


def test_memory_clear():
    memory = AgentMemory()
    memory.add("Test memory")

    memory.clear()

    assert memory.search() == []

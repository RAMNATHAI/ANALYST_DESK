
from pydantic import BaseModel, Field


class MemoryEntry(BaseModel):
    """Represents one piece of stored agent memory."""

    content: str = Field(min_length=1)
    category: str = Field(default="general", min_length=1)


class AgentMemory:
    """Stores and retrieves information for the research agent."""

    def __init__(self):
        self.entries: list[MemoryEntry] = []

    def add(self, content: str, category: str = "general") -> None:
        """Store a memory entry."""

        entry = MemoryEntry(
            content=content,
            category=category,
        )
        self.entries.append(entry)

    def search(self, category: str | None = None) -> list[MemoryEntry]:
        """Retrieve memory entries, optionally by category."""

        if category is None:
            return self.entries.copy()

        return [
            entry
            for entry in self.entries
            if entry.category == category
        ]

    def clear(self) -> None:
        """Clear all stored entries."""

        self.entries.clear()

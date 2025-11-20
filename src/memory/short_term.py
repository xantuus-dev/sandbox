"""Short-term memory for agent context management."""

from typing import Any, Dict, List, Optional
from datetime import datetime

from pydantic import BaseModel, Field


class MemoryEntry(BaseModel):
    """A single memory entry."""

    timestamp: datetime = Field(default_factory=datetime.now)
    type: str  # "observation", "action", "result", "thought"
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ShortTermMemory:
    """Short-term memory for maintaining context during agent execution.

    This stores the current conversation, observations, actions, and reasoning
    steps for the duration of a task execution.
    """

    def __init__(self, max_entries: int = 100) -> None:
        """Initialize short-term memory.

        Args:
            max_entries: Maximum number of entries to keep
        """
        self.max_entries = max_entries
        self._entries: List[MemoryEntry] = []
        self._context: Dict[str, Any] = {}

    def add(
        self,
        content: str,
        entry_type: str = "observation",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add a new memory entry.

        Args:
            content: The memory content
            entry_type: Type of memory (observation, action, result, thought)
            metadata: Optional metadata
        """
        entry = MemoryEntry(
            type=entry_type,
            content=content,
            metadata=metadata or {},
        )

        self._entries.append(entry)

        # Trim if exceeds max entries
        if len(self._entries) > self.max_entries:
            self._entries = self._entries[-self.max_entries:]

    def get_recent(self, n: int = 10, entry_type: Optional[str] = None) -> List[MemoryEntry]:
        """Get recent memory entries.

        Args:
            n: Number of entries to retrieve
            entry_type: Optional filter by entry type

        Returns:
            List of recent entries
        """
        entries = self._entries
        if entry_type:
            entries = [e for e in entries if e.type == entry_type]

        return entries[-n:]

    def get_all(self) -> List[MemoryEntry]:
        """Get all memory entries.

        Returns:
            List of all entries
        """
        return self._entries.copy()

    def set_context(self, key: str, value: Any) -> None:
        """Set a context variable.

        Args:
            key: Context key
            value: Context value
        """
        self._context[key] = value

    def get_context(self, key: str, default: Any = None) -> Any:
        """Get a context variable.

        Args:
            key: Context key
            default: Default value if key not found

        Returns:
            Context value
        """
        return self._context.get(key, default)

    def get_all_context(self) -> Dict[str, Any]:
        """Get all context variables.

        Returns:
            Dictionary of all context
        """
        return self._context.copy()

    def clear(self) -> None:
        """Clear all memory and context."""
        self._entries.clear()
        self._context.clear()

    def format_for_llm(self, max_chars: int = 4000) -> str:
        """Format memory for inclusion in LLM context.

        Args:
            max_chars: Maximum characters to include

        Returns:
            Formatted memory string
        """
        formatted = []
        total_chars = 0

        for entry in reversed(self._entries):
            entry_str = f"[{entry.type.upper()}] {entry.content}\n"
            if total_chars + len(entry_str) > max_chars:
                break

            formatted.insert(0, entry_str)
            total_chars += len(entry_str)

        return "".join(formatted)

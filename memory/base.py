"""Abstract base class for all memory backends."""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class MemoryEntry:
    """A single memory entry with metadata."""
    content: str
    role: str  # "user" or "assistant"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    memory_type: str = ""  # "buffer", "longterm", "episodic", "semantic"
    priority: int = 1
    token_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "role": self.role,
            "timestamp": self.timestamp,
            "memory_type": self.memory_type,
            "priority": self.priority,
            "token_count": self.token_count,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemoryEntry":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class BaseMemory(ABC):
    """Abstract base for all memory backends."""

    @abstractmethod
    def store(self, session_id: str, entry: MemoryEntry) -> None:
        """Store a memory entry."""
        ...

    @abstractmethod
    def retrieve(self, session_id: str, query: str = "", top_k: int = 5) -> List[MemoryEntry]:
        """Retrieve relevant memory entries."""
        ...

    @abstractmethod
    def clear(self, session_id: str) -> None:
        """Clear all memory for a session."""
        ...

    @abstractmethod
    def get_stats(self, session_id: str) -> Dict[str, Any]:
        """Get memory statistics."""
        ...

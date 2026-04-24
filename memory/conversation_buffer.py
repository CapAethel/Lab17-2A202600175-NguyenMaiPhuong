"""ConversationBufferMemory - Short-term sliding window memory.

Keeps the most recent N turns of conversation in memory.
Uses a simple deque-based buffer with configurable max size.
"""
from collections import deque
from typing import Any, Dict, List
from memory.base import BaseMemory, MemoryEntry
import config


class ConversationBufferMemory(BaseMemory):
    """In-memory conversation buffer (short-term memory).

    Stores recent conversation turns in a sliding window.
    When the buffer exceeds max_turns, oldest entries are evicted.
    """

    def __init__(self, max_turns: int = None):
        self.max_turns = max_turns or config.BUFFER_MAX_TURNS
        self._buffers: Dict[str, deque] = {}
        self._hit_count: Dict[str, int] = {}
        self._miss_count: Dict[str, int] = {}

    def _get_buffer(self, session_id: str) -> deque:
        if session_id not in self._buffers:
            self._buffers[session_id] = deque(maxlen=self.max_turns)
            self._hit_count[session_id] = 0
            self._miss_count[session_id] = 0
        return self._buffers[session_id]

    def store(self, session_id: str, entry: MemoryEntry) -> None:
        """Store a conversation turn in the buffer."""
        entry.memory_type = "buffer"
        entry.priority = config.PRIORITY_BUFFER
        buf = self._get_buffer(session_id)
        buf.append(entry)

    def retrieve(self, session_id: str, query: str = "", top_k: int = 5) -> List[MemoryEntry]:
        """Retrieve recent conversation turns.

        Returns the last `top_k` turns from the buffer.
        Since this is short-term memory, query is ignored - we always
        return the most recent context.
        """
        buf = self._get_buffer(session_id)
        entries = list(buf)[-top_k:]
        if entries:
            self._hit_count[session_id] = self._hit_count.get(session_id, 0) + 1
        else:
            self._miss_count[session_id] = self._miss_count.get(session_id, 0) + 1
        return entries

    def clear(self, session_id: str) -> None:
        """Clear the buffer for a session."""
        if session_id in self._buffers:
            self._buffers[session_id].clear()

    def get_all(self, session_id: str) -> List[MemoryEntry]:
        """Get all entries in the buffer."""
        return list(self._get_buffer(session_id))

    def get_stats(self, session_id: str) -> Dict[str, Any]:
        """Get buffer statistics."""
        buf = self._get_buffer(session_id)
        hits = self._hit_count.get(session_id, 0)
        misses = self._miss_count.get(session_id, 0)
        total = hits + misses
        return {
            "type": "conversation_buffer",
            "current_size": len(buf),
            "max_size": self.max_turns,
            "hit_count": hits,
            "miss_count": misses,
            "hit_rate": hits / total if total > 0 else 0.0,
        }

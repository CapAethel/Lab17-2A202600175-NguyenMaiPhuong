"""RedisLongTermMemory - Persistent long-term memory with TTL.

Uses Redis for durable key-value storage of user facts and preferences.
Falls back to an in-memory dict if Redis is not available.
"""
import json
import logging
from typing import Any, Dict, List
from memory.base import BaseMemory, MemoryEntry
import config

logger = logging.getLogger(__name__)


class RedisLongTermMemory(BaseMemory):
    """Redis-backed long-term memory.

    Stores important facts, user preferences, and key information
    that should persist across sessions. Falls back to in-memory
    dict if Redis is unavailable.
    """

    def __init__(self, redis_url: str = None, ttl: int = None):
        self.redis_url = redis_url or config.REDIS_URL
        self.ttl = ttl or config.REDIS_TTL_SECONDS
        self._client = None
        self._fallback: Dict[str, List[Dict]] = {}
        self._using_fallback = False
        self._hit_count: Dict[str, int] = {}
        self._miss_count: Dict[str, int] = {}
        self._connect()

    def _connect(self):
        """Attempt to connect to Redis, fallback to in-memory."""
        try:
            import redis
            self._client = redis.from_url(self.redis_url, decode_responses=True)
            self._client.ping()
            logger.info("Connected to Redis at %s", self.redis_url)
        except Exception as e:
            logger.warning("Redis unavailable (%s), using in-memory fallback.", e)
            self._client = None
            self._using_fallback = True

    def _redis_key(self, session_id: str) -> str:
        return f"memory:longterm:{session_id}"

    def store(self, session_id: str, entry: MemoryEntry) -> None:
        """Store a fact/preference in long-term memory."""
        entry.memory_type = "longterm"
        entry.priority = config.PRIORITY_SYSTEM
        data = json.dumps(entry.to_dict())

        if self._client and not self._using_fallback:
            try:
                key = self._redis_key(session_id)
                self._client.rpush(key, data)
                self._client.expire(key, self.ttl)
                return
            except Exception as e:
                logger.warning("Redis store failed: %s", e)

        # Fallback to in-memory
        if session_id not in self._fallback:
            self._fallback[session_id] = []
        self._fallback[session_id].append(entry.to_dict())

    def retrieve(self, session_id: str, query: str = "", top_k: int = 5) -> List[MemoryEntry]:
        """Retrieve long-term memories.

        Returns all stored facts/preferences for a session.
        If query is provided, filters entries containing the query text.
        """
        entries = []

        if self._client and not self._using_fallback:
            try:
                key = self._redis_key(session_id)
                raw_entries = self._client.lrange(key, 0, -1)
                for raw in raw_entries:
                    data = json.loads(raw)
                    entries.append(MemoryEntry.from_dict(data))
            except Exception as e:
                logger.warning("Redis retrieve failed: %s", e)
        else:
            for data in self._fallback.get(session_id, []):
                entries.append(MemoryEntry.from_dict(data))

        # Filter by query if provided
        if query:
            query_lower = query.lower()
            entries = [e for e in entries if query_lower in e.content.lower()]

        # Track hit/miss
        if entries:
            self._hit_count[session_id] = self._hit_count.get(session_id, 0) + 1
        else:
            self._miss_count[session_id] = self._miss_count.get(session_id, 0) + 1

        return entries[-top_k:]

    def clear(self, session_id: str) -> None:
        """Clear long-term memory for a session."""
        if self._client and not self._using_fallback:
            try:
                self._client.delete(self._redis_key(session_id))
            except Exception:
                pass
        self._fallback.pop(session_id, None)

    def get_stats(self, session_id: str) -> Dict[str, Any]:
        """Get long-term memory statistics."""
        count = 0
        if self._client and not self._using_fallback:
            try:
                count = self._client.llen(self._redis_key(session_id))
            except Exception:
                pass
        else:
            count = len(self._fallback.get(session_id, []))

        hits = self._hit_count.get(session_id, 0)
        misses = self._miss_count.get(session_id, 0)
        total = hits + misses
        return {
            "type": "redis_longterm",
            "using_fallback": self._using_fallback,
            "entry_count": count,
            "hit_count": hits,
            "miss_count": misses,
            "hit_rate": hits / total if total > 0 else 0.0,
        }

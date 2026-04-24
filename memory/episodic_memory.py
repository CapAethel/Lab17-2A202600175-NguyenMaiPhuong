"""EpisodicMemory - JSON-based episodic experience logging.

Stores structured episodes (problem → action → outcome) as JSON files.
Useful for experience recall - learning from past interactions.
"""
import json
import os
import logging
from datetime import datetime
from typing import Any, Dict, List
from memory.base import BaseMemory, MemoryEntry
import config

logger = logging.getLogger(__name__)


class EpisodicMemory(BaseMemory):
    """JSON file-based episodic memory.

    Records structured episodes with context about what happened,
    what was tried, and what the outcome was. Enables experience-based
    recall for similar future situations.
    """

    def __init__(self, log_dir: str = None):
        self.log_dir = log_dir or config.EPISODIC_LOG_DIR
        os.makedirs(self.log_dir, exist_ok=True)
        self._hit_count: Dict[str, int] = {}
        self._miss_count: Dict[str, int] = {}

    def _log_path(self, session_id: str) -> str:
        return os.path.join(self.log_dir, f"{session_id}.json")

    def _load_episodes(self, session_id: str) -> List[Dict]:
        path = self._log_path(session_id)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning("Failed to load episodic log %s: %s", path, e)
        return []

    def _save_episodes(self, session_id: str, episodes: List[Dict]) -> None:
        path = self._log_path(session_id)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(episodes, f, indent=2, ensure_ascii=False)
        except IOError as e:
            logger.error("Failed to save episodic log %s: %s", path, e)

    def store(self, session_id: str, entry: MemoryEntry) -> None:
        """Store an episodic memory entry.

        The entry's metadata should contain episode structure:
        - situation: what was the context
        - action: what was done
        - outcome: what happened as a result
        """
        entry.memory_type = "episodic"
        entry.priority = config.PRIORITY_EPISODIC

        episodes = self._load_episodes(session_id)
        episode = {
            "timestamp": entry.timestamp,
            "content": entry.content,
            "role": entry.role,
            "situation": entry.metadata.get("situation", ""),
            "action": entry.metadata.get("action", ""),
            "outcome": entry.metadata.get("outcome", ""),
            "tags": entry.metadata.get("tags", []),
        }
        episodes.append(episode)
        self._save_episodes(session_id, episodes)

    def retrieve(self, session_id: str, query: str = "", top_k: int = 5) -> List[MemoryEntry]:
        """Retrieve episodic memories.

        If query is provided, filters episodes by matching content,
        situation, action, outcome, or tags.
        """
        episodes = self._load_episodes(session_id)

        if query:
            query_lower = query.lower()
            scored = []
            for ep in episodes:
                score = 0
                searchable = f"{ep.get('content', '')} {ep.get('situation', '')} {ep.get('action', '')} {ep.get('outcome', '')} {' '.join(ep.get('tags', []))}"
                if query_lower in searchable.lower():
                    score += 2
                # Partial word matching
                for word in query_lower.split():
                    if word in searchable.lower():
                        score += 1
                if score > 0:
                    scored.append((score, ep))
            scored.sort(key=lambda x: x[0], reverse=True)
            episodes = [ep for _, ep in scored[:top_k]]
        else:
            episodes = episodes[-top_k:]

        entries = []
        for ep in episodes:
            entry = MemoryEntry(
                content=ep.get("content", ""),
                role=ep.get("role", "assistant"),
                timestamp=ep.get("timestamp", ""),
                memory_type="episodic",
                priority=config.PRIORITY_EPISODIC,
                metadata={
                    "situation": ep.get("situation", ""),
                    "action": ep.get("action", ""),
                    "outcome": ep.get("outcome", ""),
                    "tags": ep.get("tags", []),
                },
            )
            entries.append(entry)

        if entries:
            self._hit_count[session_id] = self._hit_count.get(session_id, 0) + 1
        else:
            self._miss_count[session_id] = self._miss_count.get(session_id, 0) + 1

        return entries

    def store_episode(
        self,
        session_id: str,
        situation: str,
        action: str,
        outcome: str,
        tags: List[str] = None,
    ) -> None:
        """Convenience method to store a structured episode."""
        entry = MemoryEntry(
            content=f"Situation: {situation}\nAction: {action}\nOutcome: {outcome}",
            role="system",
            metadata={
                "situation": situation,
                "action": action,
                "outcome": outcome,
                "tags": tags or [],
            },
        )
        self.store(session_id, entry)

    def clear(self, session_id: str) -> None:
        """Clear episodic memory for a session."""
        path = self._log_path(session_id)
        if os.path.exists(path):
            os.remove(path)

    def get_stats(self, session_id: str) -> Dict[str, Any]:
        """Get episodic memory statistics."""
        episodes = self._load_episodes(session_id)
        hits = self._hit_count.get(session_id, 0)
        misses = self._miss_count.get(session_id, 0)
        total = hits + misses
        return {
            "type": "episodic",
            "episode_count": len(episodes),
            "log_file": self._log_path(session_id),
            "hit_count": hits,
            "miss_count": misses,
            "hit_rate": hits / total if total > 0 else 0.0,
        }

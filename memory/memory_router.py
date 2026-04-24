"""MemoryRouter - Intelligent routing of queries to appropriate memory backends.

Classifies query intent and selects the best memory backend(s) to retrieve
relevant context. Supports 3 intent categories:
- preference: user preferences, likes/dislikes → Redis long-term
- factual: facts, definitions, specific info → Semantic + Buffer
- experience: past experiences, what happened → Episodic
"""
import logging
import re
from typing import Any, Dict, List, Tuple
from memory.base import MemoryEntry
from memory.conversation_buffer import ConversationBufferMemory
from memory.redis_memory import RedisLongTermMemory
from memory.episodic_memory import EpisodicMemory
from memory.semantic_memory import SemanticMemory

logger = logging.getLogger(__name__)

# Intent classification keywords
PREFERENCE_KEYWORDS = [
    "prefer", "like", "favorite", "favourite", "love", "hate", "dislike",
    "want", "wish", "rather", "choose", "thích", "yêu thích", "ghét",
    "muốn", "ưa", "sở thích", "my name", "tên tôi", "call me",
    "remember that i", "nhớ rằng",
]

EXPERIENCE_KEYWORDS = [
    "last time", "before", "previously", "remember when", "earlier",
    "history", "past", "happened", "tried", "lần trước", "trước đây",
    "đã từng", "kinh nghiệm", "experience", "what did i", "what happened",
]

FACTUAL_KEYWORDS = [
    "what is", "how to", "explain", "define", "tell me about",
    "describe", "why", "when", "where", "who", "which",
    "là gì", "thế nào", "giải thích", "tại sao", "khi nào",
    "how does", "what are", "can you explain",
]


class MemoryRouter:
    """Routes queries to the most appropriate memory backend(s).

    Analyzes query intent and retrieves from the best matching memory type.
    Also handles storing memories to the appropriate backend based on content.
    """

    def __init__(
        self,
        buffer: ConversationBufferMemory,
        redis_mem: RedisLongTermMemory,
        episodic: EpisodicMemory,
        semantic: SemanticMemory,
    ):
        self.buffer = buffer
        self.redis_mem = redis_mem
        self.episodic = episodic
        self.semantic = semantic
        self._route_log: List[Dict] = []

    def classify_intent(self, query: str) -> str:
        """Classify the query intent.

        Returns one of: 'preference', 'experience', 'factual', 'general'
        """
        query_lower = query.lower()

        # Score each category
        scores = {
            "preference": 0,
            "experience": 0,
            "factual": 0,
        }

        for kw in PREFERENCE_KEYWORDS:
            if kw in query_lower:
                scores["preference"] += 1

        for kw in EXPERIENCE_KEYWORDS:
            if kw in query_lower:
                scores["experience"] += 1

        for kw in FACTUAL_KEYWORDS:
            if kw in query_lower:
                scores["factual"] += 1

        max_score = max(scores.values())
        if max_score == 0:
            return "general"

        return max(scores, key=scores.get)

    def route_retrieve(
        self, session_id: str, query: str, top_k: int = 5
    ) -> Tuple[List[MemoryEntry], Dict[str, Any]]:
        """Route a query to the appropriate memory backend(s) for retrieval.

        Returns:
            - List of MemoryEntry from the selected backend(s)
            - Routing metadata dict
        """
        intent = self.classify_intent(query)
        all_entries: List[MemoryEntry] = []
        sources_used = []

        # Always include buffer (short-term context is always relevant)
        buffer_entries = self.buffer.retrieve(session_id, query, top_k=top_k)
        if buffer_entries:
            all_entries.extend(buffer_entries)
            sources_used.append("buffer")

        if intent == "preference":
            # Check long-term memory for user preferences
            lt_entries = self.redis_mem.retrieve(session_id, query, top_k=top_k)
            if lt_entries:
                all_entries.extend(lt_entries)
                sources_used.append("longterm")

        elif intent == "experience":
            # Check episodic memory for past experiences
            ep_entries = self.episodic.retrieve(session_id, query, top_k=top_k)
            if ep_entries:
                all_entries.extend(ep_entries)
                sources_used.append("episodic")

        elif intent == "factual":
            # Check semantic memory for relevant knowledge
            sem_entries = self.semantic.retrieve(session_id, query, top_k=top_k)
            if sem_entries:
                all_entries.extend(sem_entries)
                sources_used.append("semantic")

        else:  # general
            # Try semantic as fallback for general queries
            sem_entries = self.semantic.retrieve(session_id, query, top_k=3)
            if sem_entries:
                all_entries.extend(sem_entries)
                sources_used.append("semantic")

        route_info = {
            "intent": intent,
            "sources_used": sources_used,
            "entries_retrieved": len(all_entries),
        }
        self._route_log.append(route_info)
        logger.info("Query routed: intent=%s, sources=%s, entries=%d",
                     intent, sources_used, len(all_entries))

        return all_entries, route_info

    def route_store(
        self, session_id: str, entry: MemoryEntry, query: str = ""
    ) -> List[str]:
        """Route a memory entry to the appropriate backend(s) for storage.

        Determines which backend(s) should store this entry based on content.
        Returns list of backends that stored the entry.
        """
        stored_in = []
        content_lower = entry.content.lower()

        # Always store in buffer (short-term)
        self.buffer.store(session_id, MemoryEntry(
            content=entry.content,
            role=entry.role,
            timestamp=entry.timestamp,
            metadata=entry.metadata,
        ))
        stored_in.append("buffer")

        # Store in semantic memory for future similarity search
        self.semantic.store(session_id, MemoryEntry(
            content=entry.content,
            role=entry.role,
            timestamp=entry.timestamp,
            metadata=entry.metadata,
        ))
        stored_in.append("semantic")

        # Check if it contains preference/fact info → store in long-term
        is_preference = any(kw in content_lower for kw in PREFERENCE_KEYWORDS)
        has_personal_info = bool(re.search(
            r"(my name is|i am|i\'m|tên tôi|tôi là|i prefer|i like|i hate)", content_lower
        ))
        if is_preference or has_personal_info:
            self.redis_mem.store(session_id, MemoryEntry(
                content=entry.content,
                role=entry.role,
                timestamp=entry.timestamp,
                metadata=entry.metadata,
            ))
            stored_in.append("longterm")

        return stored_in

    def store_episode(
        self,
        session_id: str,
        situation: str,
        action: str,
        outcome: str,
        tags: List[str] = None,
    ) -> None:
        """Store a structured episode in episodic memory."""
        self.episodic.store_episode(session_id, situation, action, outcome, tags)

    def get_all_stats(self, session_id: str) -> Dict[str, Any]:
        """Get statistics from all memory backends."""
        return {
            "buffer": self.buffer.get_stats(session_id),
            "longterm": self.redis_mem.get_stats(session_id),
            "episodic": self.episodic.get_stats(session_id),
            "semantic": self.semantic.get_stats(session_id),
            "route_log": self._route_log[-20:],  # Last 20 routing decisions
        }

"""ContextWindowManager - Auto-trim and priority-based eviction.

Manages the context window to stay within token limits.
Uses a 4-level priority hierarchy for eviction:
  Level 4 (SYSTEM): System prompts, critical instructions - never evicted
  Level 3 (SEMANTIC): Semantically relevant memories - evicted last
  Level 2 (EPISODIC): Past experience entries - evicted second
  Level 1 (BUFFER): Recent conversation turns - evicted first
"""
import logging
from typing import Any, Dict, List, Tuple
import tiktoken
from memory.base import MemoryEntry
import config

logger = logging.getLogger(__name__)


class ContextWindowManager:
    """Manages context window size with priority-based eviction.

    Ensures the total context sent to the LLM stays within token limits
    by intelligently trimming lower-priority content first.
    """

    def __init__(self, max_tokens: int = None, encoding_name: str = None):
        self.max_tokens = max_tokens or config.MAX_CONTEXT_TOKENS
        self.encoding_name = encoding_name or config.ENCODING_MODEL
        try:
            self._encoder = tiktoken.get_encoding(self.encoding_name)
        except Exception:
            self._encoder = tiktoken.get_encoding("cl100k_base")

        self._trim_stats = {
            "total_trims": 0,
            "tokens_evicted": 0,
            "entries_evicted": 0,
        }

    def count_tokens(self, text: str) -> int:
        """Count tokens in a text string."""
        return len(self._encoder.encode(text))

    def count_entry_tokens(self, entry: MemoryEntry) -> int:
        """Count tokens in a memory entry and update its token_count."""
        tokens = self.count_tokens(f"{entry.role}: {entry.content}")
        entry.token_count = tokens
        return tokens

    def fit_to_context(
        self,
        entries: List[MemoryEntry],
        system_prompt: str = "",
        reserve_tokens: int = 500,
    ) -> Tuple[List[MemoryEntry], Dict[str, Any]]:
        """Fit memory entries into the context window.

        Applies priority-based eviction to stay within token limits.
        Higher priority entries are kept, lower priority ones are trimmed first.

        Args:
            entries: List of memory entries to fit
            system_prompt: System prompt (always included, counts against budget)
            reserve_tokens: Tokens to reserve for the model response

        Returns:
            - Fitted list of MemoryEntry
            - Trim metadata dict
        """
        available_tokens = self.max_tokens - reserve_tokens
        system_tokens = self.count_tokens(system_prompt) if system_prompt else 0
        available_tokens -= system_tokens

        # Count tokens for all entries
        for entry in entries:
            self.count_entry_tokens(entry)

        total_tokens = sum(e.token_count for e in entries)

        if total_tokens <= available_tokens:
            return entries, {
                "trimmed": False,
                "total_tokens": total_tokens + system_tokens,
                "available_tokens": self.max_tokens - reserve_tokens,
                "entries_kept": len(entries),
                "entries_evicted": 0,
            }

        # Need to trim - sort by priority (ascending) so we evict low priority first
        # Within same priority, evict older entries first (by index)
        indexed = [(i, e) for i, e in enumerate(entries)]
        indexed.sort(key=lambda x: (x[1].priority, x[0]))

        kept = []
        evicted = []
        running_tokens = 0

        # First pass: add high-priority entries from the sorted list (reversed)
        for i, entry in reversed(indexed):
            if running_tokens + entry.token_count <= available_tokens:
                kept.append((i, entry))
                running_tokens += entry.token_count
            else:
                evicted.append(entry)

        # Restore original order
        kept.sort(key=lambda x: x[0])
        fitted = [e for _, e in kept]

        tokens_evicted = sum(e.token_count for e in evicted)
        self._trim_stats["total_trims"] += 1
        self._trim_stats["tokens_evicted"] += tokens_evicted
        self._trim_stats["entries_evicted"] += len(evicted)

        trim_info = {
            "trimmed": True,
            "total_tokens": running_tokens + system_tokens,
            "available_tokens": self.max_tokens - reserve_tokens,
            "entries_kept": len(fitted),
            "entries_evicted": len(evicted),
            "tokens_evicted": tokens_evicted,
            "evicted_types": [e.memory_type for e in evicted],
        }

        logger.info("Context trimmed: kept=%d, evicted=%d, tokens_evicted=%d",
                     len(fitted), len(evicted), tokens_evicted)

        return fitted, trim_info

    def build_context_messages(
        self,
        entries: List[MemoryEntry],
        system_prompt: str,
        current_query: str,
    ) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
        """Build final message list for the LLM.

        Combines system prompt, fitted memory entries, and current query
        into a properly formatted message list.

        Returns:
            - List of message dicts (role, content)
            - Context metadata
        """
        # Fit entries to context
        fitted, trim_info = self.fit_to_context(entries, system_prompt)

        messages = []

        # System prompt
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # Memory context (grouped by type)
        memory_context_parts = []
        for entry in fitted:
            prefix = f"[{entry.memory_type}]" if entry.memory_type else ""
            memory_context_parts.append(f"{prefix} {entry.role}: {entry.content}")

        if memory_context_parts:
            memory_block = "\n".join(memory_context_parts)
            messages.append({
                "role": "system",
                "content": f"Relevant memory context:\n{memory_block}",
            })

        # Current user query
        messages.append({"role": "user", "content": current_query})

        # Calculate total tokens
        total_tokens = sum(self.count_tokens(m["content"]) for m in messages)
        trim_info["final_token_count"] = total_tokens

        return messages, trim_info

    def get_stats(self) -> Dict[str, Any]:
        """Get context manager statistics."""
        return {
            "max_tokens": self.max_tokens,
            "encoding": self.encoding_name,
            **self._trim_stats,
        }

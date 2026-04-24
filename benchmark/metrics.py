"""Metrics calculator for benchmark evaluation.

Calculates:
- Response Relevance: How well the response addresses recall expectations
- Context Utilization: How effectively memory context is used
- Token Efficiency: Token usage comparison between memory and no-memory agents
- Memory Hit Rate: Per-backend memory hit rates
"""
from typing import Any, Dict, List, Optional


class MetricsCalculator:
    """Calculates evaluation metrics for benchmark comparison."""

    @staticmethod
    def response_relevance(
        response: str, expected_recalls: Optional[str]
    ) -> float:
        """Calculate response relevance score (0.0 - 1.0).

        Checks how many expected recall keywords appear in the response.
        """
        if not expected_recalls:
            return 1.0  # No expectation, so any response is "relevant"

        keywords = [kw.strip().lower() for kw in expected_recalls.split(",")]
        if not keywords:
            return 1.0

        found = sum(1 for kw in keywords if kw in response.lower())
        return found / len(keywords)

    @staticmethod
    def context_utilization(
        route_info: Dict[str, Any], trim_info: Dict[str, Any]
    ) -> float:
        """Calculate context utilization score (0.0 - 1.0).

        Measures how well the agent uses its memory retrieval capabilities.
        Higher score = more sources used and less context wasted.
        """
        sources_used = len(route_info.get("sources_used", []))
        entries_retrieved = route_info.get("entries_retrieved", 0)
        entries_kept = trim_info.get("entries_kept", 0)
        entries_evicted = trim_info.get("entries_evicted", 0)

        # Source diversity score (0-4 sources possible)
        source_score = min(sources_used / 2.0, 1.0)

        # Retention efficiency (how much retrieved context was kept)
        if entries_retrieved > 0:
            retention = entries_kept / entries_retrieved
        else:
            retention = 0.0

        # Combined score
        return 0.6 * source_score + 0.4 * retention

    @staticmethod
    def token_efficiency(
        memory_tokens: Dict[str, int], no_memory_tokens: Dict[str, int]
    ) -> Dict[str, Any]:
        """Calculate token efficiency comparison.

        Returns metrics about token usage between memory and no-memory agents.
        """
        mem_total = memory_tokens.get("total_tokens", 0)
        no_mem_total = no_memory_tokens.get("total_tokens", 0)

        return {
            "memory_tokens": mem_total,
            "no_memory_tokens": no_mem_total,
            "token_difference": mem_total - no_mem_total,
            "efficiency_ratio": no_mem_total / mem_total if mem_total > 0 else 0,
            # Lower is better for memory agent if it achieves better results
            "memory_prompt_tokens": memory_tokens.get("prompt_tokens", 0),
            "memory_completion_tokens": memory_tokens.get("completion_tokens", 0),
            "no_memory_prompt_tokens": no_memory_tokens.get("prompt_tokens", 0),
            "no_memory_completion_tokens": no_memory_tokens.get("completion_tokens", 0),
        }

    @staticmethod
    def memory_hit_rate(stats: Dict[str, Any]) -> Dict[str, float]:
        """Calculate memory hit rate per backend.

        Returns hit rate for each memory backend from their stats.
        """
        hit_rates = {}
        for backend_name in ["buffer", "longterm", "episodic", "semantic"]:
            backend_stats = stats.get(backend_name, {})
            hit_rates[backend_name] = backend_stats.get("hit_rate", 0.0)

        # Overall hit rate
        total_hits = sum(
            stats.get(b, {}).get("hit_count", 0)
            for b in ["buffer", "longterm", "episodic", "semantic"]
        )
        total_attempts = sum(
            stats.get(b, {}).get("hit_count", 0) + stats.get(b, {}).get("miss_count", 0)
            for b in ["buffer", "longterm", "episodic", "semantic"]
        )
        hit_rates["overall"] = total_hits / total_attempts if total_attempts > 0 else 0.0

        return hit_rates

    @staticmethod
    def aggregate_conversation_metrics(
        turn_metrics: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Aggregate metrics across all turns of a conversation."""
        if not turn_metrics:
            return {}

        relevance_scores = [m.get("relevance", 0) for m in turn_metrics]
        context_scores = [m.get("context_util", 0) for m in turn_metrics]

        total_mem_tokens = sum(
            m.get("token_efficiency", {}).get("memory_tokens", 0)
            for m in turn_metrics
        )
        total_no_mem_tokens = sum(
            m.get("token_efficiency", {}).get("no_memory_tokens", 0)
            for m in turn_metrics
        )

        return {
            "avg_relevance": sum(relevance_scores) / len(relevance_scores),
            "avg_context_utilization": sum(context_scores) / len(context_scores),
            "total_memory_tokens": total_mem_tokens,
            "total_no_memory_tokens": total_no_mem_tokens,
            "token_savings": total_no_mem_tokens - total_mem_tokens,
            "turns_evaluated": len(turn_metrics),
        }

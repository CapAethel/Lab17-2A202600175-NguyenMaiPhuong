"""Benchmark runner - Executes test conversations on both agents.

Runs all 10 test conversations through both the memory agent and
the no-memory baseline agent, collecting metrics at each turn.
"""
import logging
import time
from typing import Any, Dict, List
from benchmark.conversations import TEST_CONVERSATIONS
from benchmark.metrics import MetricsCalculator
from agent.graph import (
    build_memory_agent,
    build_no_memory_agent,
    run_memory_agent,
    run_no_memory_agent,
)

logger = logging.getLogger(__name__)


class BenchmarkRunner:
    """Runs benchmark comparing memory vs no-memory agents."""

    def __init__(self, model_name: str = None, api_key: str = None):
        self.model_name = model_name
        self.api_key = api_key
        self.metrics = MetricsCalculator()
        self.results: List[Dict[str, Any]] = []

    def run_all(self, conversations: List[Dict] = None) -> List[Dict[str, Any]]:
        """Run all benchmark conversations.

        Args:
            conversations: Optional list of conversations to test.
                          Defaults to TEST_CONVERSATIONS.

        Returns:
            List of per-conversation result dicts.
        """
        convos = conversations or TEST_CONVERSATIONS

        # Build both agents
        print("=" * 60)
        print("Building Memory Agent...")
        mem_graph, router, ctx_manager = build_memory_agent(
            model_name=self.model_name,
            api_key=self.api_key,
        )

        print("Building No-Memory Baseline Agent...")
        no_mem_graph = build_no_memory_agent(
            model_name=self.model_name,
            api_key=self.api_key,
        )

        print(f"Running benchmark on {len(convos)} conversations...")
        print("=" * 60)

        self.results = []

        for idx, conv in enumerate(convos):
            conv_result = self._run_conversation(
                conv, idx, len(convos), mem_graph, no_mem_graph, router, ctx_manager
            )
            self.results.append(conv_result)

        return self.results

    def _run_conversation(
        self,
        conv: Dict,
        idx: int,
        total: int,
        mem_graph,
        no_mem_graph,
        router,
        ctx_manager,
    ) -> Dict[str, Any]:
        """Run a single conversation through both agents."""
        conv_id = conv["id"]
        conv_name = conv["name"]
        turns = conv["turns"]
        expected_recalls = conv.get("expected_recalls", [])

        print(f"\n[{idx+1}/{total}] {conv_name}")
        print(f"  Turns: {len(turns)}")

        turn_metrics = []
        no_mem_history = []

        # Clear memory for this session
        router.buffer.clear(conv_id)
        router.redis_mem.clear(conv_id)
        router.episodic.clear(conv_id)
        router.semantic.clear(conv_id)

        for turn_idx, turn in enumerate(turns):
            query = turn["content"]
            expected = expected_recalls[turn_idx] if turn_idx < len(expected_recalls) else None

            print(f"  Turn {turn_idx+1}: {query[:60]}...")

            # --- Memory Agent ---
            start_time = time.time()
            try:
                mem_result = run_memory_agent(mem_graph, conv_id, query)
                mem_response = mem_result.get("response", "")
                mem_token_usage = mem_result.get("token_usage", {})
                mem_route_info = mem_result.get("route_info", {})
                mem_trim_info = mem_result.get("trim_info", {})
            except Exception as e:
                logger.error("Memory agent error: %s", e)
                mem_response = f"[ERROR: {e}]"
                mem_token_usage = {}
                mem_route_info = {}
                mem_trim_info = {}
            mem_time = time.time() - start_time

            # --- No-Memory Agent ---
            start_time = time.time()
            try:
                no_mem_result = run_no_memory_agent(
                    no_mem_graph, conv_id, query, no_mem_history
                )
                no_mem_response = no_mem_result.get("response", "")
                no_mem_token_usage = no_mem_result.get("token_usage", {})
                no_mem_history = no_mem_result.get("simple_history", [])
            except Exception as e:
                logger.error("No-memory agent error: %s", e)
                no_mem_response = f"[ERROR: {e}]"
                no_mem_token_usage = {}
            no_mem_time = time.time() - start_time

            # Calculate metrics
            mem_relevance = self.metrics.response_relevance(mem_response, expected)
            no_mem_relevance = self.metrics.response_relevance(no_mem_response, expected)
            context_util = self.metrics.context_utilization(mem_route_info, mem_trim_info)
            token_eff = self.metrics.token_efficiency(mem_token_usage, no_mem_token_usage)

            turn_metric = {
                "turn": turn_idx + 1,
                "query": query,
                "expected_recall": expected,
                "memory_response": mem_response[:300],
                "no_memory_response": no_mem_response[:300],
                "relevance": mem_relevance,
                "no_memory_relevance": no_mem_relevance,
                "context_util": context_util,
                "token_efficiency": token_eff,
                "memory_time": mem_time,
                "no_memory_time": no_mem_time,
                "route_info": mem_route_info,
            }
            turn_metrics.append(turn_metric)

            print(f"    Memory Relevance: {mem_relevance:.2f} | "
                  f"No-Memory Relevance: {no_mem_relevance:.2f} | "
                  f"Context Util: {context_util:.2f}")

        # Aggregate conversation metrics
        agg = self.metrics.aggregate_conversation_metrics(turn_metrics)

        # Get memory stats
        all_stats = router.get_all_stats(conv_id)
        hit_rates = self.metrics.memory_hit_rate(all_stats)

        conv_result = {
            "conversation_id": conv_id,
            "conversation_name": conv_name,
            "description": conv.get("description", ""),
            "turn_metrics": turn_metrics,
            "aggregated": agg,
            "memory_stats": all_stats,
            "hit_rates": hit_rates,
        }

        print(f"  -> Avg Relevance: Memory={agg.get('avg_relevance', 0):.2f} | "
              f"Context Util={agg.get('avg_context_utilization', 0):.2f}")
        print(f"  -> Hit Rates: {hit_rates}")

        return conv_result

    def get_summary(self) -> Dict[str, Any]:
        """Get overall benchmark summary."""
        if not self.results:
            return {"error": "No results. Run benchmark first."}

        all_relevance = []
        all_no_mem_relevance = []
        all_context_util = []
        total_mem_tokens = 0
        total_no_mem_tokens = 0

        for conv in self.results:
            agg = conv.get("aggregated", {})
            all_relevance.append(agg.get("avg_relevance", 0))
            all_context_util.append(agg.get("avg_context_utilization", 0))
            total_mem_tokens += agg.get("total_memory_tokens", 0)
            total_no_mem_tokens += agg.get("total_no_memory_tokens", 0)

            for tm in conv.get("turn_metrics", []):
                all_no_mem_relevance.append(tm.get("no_memory_relevance", 0))

        # Overall hit rates
        all_hit_rates = {}
        for conv in self.results:
            for backend, rate in conv.get("hit_rates", {}).items():
                if backend not in all_hit_rates:
                    all_hit_rates[backend] = []
                all_hit_rates[backend].append(rate)

        avg_hit_rates = {
            k: sum(v) / len(v) if v else 0 for k, v in all_hit_rates.items()
        }

        return {
            "total_conversations": len(self.results),
            "avg_memory_relevance": sum(all_relevance) / len(all_relevance) if all_relevance else 0,
            "avg_no_memory_relevance": sum(all_no_mem_relevance) / len(all_no_mem_relevance) if all_no_mem_relevance else 0,
            "avg_context_utilization": sum(all_context_util) / len(all_context_util) if all_context_util else 0,
            "total_memory_tokens": total_mem_tokens,
            "total_no_memory_tokens": total_no_mem_tokens,
            "token_savings": total_no_mem_tokens - total_mem_tokens,
            "avg_hit_rates": avg_hit_rates,
        }

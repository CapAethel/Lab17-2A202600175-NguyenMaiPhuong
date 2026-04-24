"""Benchmark report generator.

Generates formatted markdown and console reports from benchmark results.
"""
import json
import os
from datetime import datetime
from typing import Any, Dict, List
from tabulate import tabulate


def generate_report(
    results: List[Dict[str, Any]],
    summary: Dict[str, Any],
    output_dir: str = ".",
) -> str:
    """Generate a markdown benchmark report.

    Args:
        results: Per-conversation results from BenchmarkRunner
        summary: Overall summary from BenchmarkRunner.get_summary()
        output_dir: Directory to save the report

    Returns:
        Path to the generated report file
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = os.path.join(output_dir, f"benchmark_report_{timestamp}.md")

    lines = []
    lines.append("# Multi-Memory Agent Benchmark Report")
    lines.append(f"\n**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Conversations Tested**: {summary.get('total_conversations', 0)}")
    lines.append("")

    # --- Overall Summary Table ---
    lines.append("## 1. Overall Summary")
    lines.append("")
    summary_table = [
        ["Metric", "Memory Agent", "No-Memory Agent", "Difference"],
        ["Avg Response Relevance",
         f"{summary.get('avg_memory_relevance', 0):.3f}",
         f"{summary.get('avg_no_memory_relevance', 0):.3f}",
         f"{summary.get('avg_memory_relevance', 0) - summary.get('avg_no_memory_relevance', 0):+.3f}"],
        ["Avg Context Utilization",
         f"{summary.get('avg_context_utilization', 0):.3f}",
         "N/A", "N/A"],
        ["Total Tokens Used",
         f"{summary.get('total_memory_tokens', 0):,}",
         f"{summary.get('total_no_memory_tokens', 0):,}",
         f"{summary.get('token_savings', 0):+,}"],
    ]
    lines.append(tabulate(summary_table, headers="firstrow", tablefmt="github"))
    lines.append("")

    # --- Per-Conversation Results ---
    lines.append("## 2. Per-Conversation Results")
    lines.append("")
    conv_table = [["Conversation", "Avg Relevance (Mem)", "Avg Relevance (No-Mem)",
                   "Context Util", "Mem Tokens", "No-Mem Tokens"]]
    for conv in results:
        agg = conv.get("aggregated", {})
        turn_metrics = conv.get("turn_metrics", [])
        no_mem_rel = sum(t.get("no_memory_relevance", 0) for t in turn_metrics)
        no_mem_rel = no_mem_rel / len(turn_metrics) if turn_metrics else 0
        conv_table.append([
            conv["conversation_name"],
            f"{agg.get('avg_relevance', 0):.3f}",
            f"{no_mem_rel:.3f}",
            f"{agg.get('avg_context_utilization', 0):.3f}",
            f"{agg.get('total_memory_tokens', 0):,}",
            f"{agg.get('total_no_memory_tokens', 0):,}",
        ])
    lines.append(tabulate(conv_table, headers="firstrow", tablefmt="github"))
    lines.append("")

    # --- Memory Hit Rate Analysis ---
    lines.append("## 3. Memory Hit Rate Analysis")
    lines.append("")
    hit_rates = summary.get("avg_hit_rates", {})
    hr_table = [["Memory Backend", "Avg Hit Rate"]]
    for backend in ["buffer", "longterm", "episodic", "semantic", "overall"]:
        rate = hit_rates.get(backend, 0)
        hr_table.append([backend.capitalize(), f"{rate:.1%}"])
    lines.append(tabulate(hr_table, headers="firstrow", tablefmt="github"))
    lines.append("")

    # --- Token Budget Breakdown ---
    lines.append("## 4. Token Budget Breakdown")
    lines.append("")
    for conv in results:
        lines.append(f"### {conv['conversation_name']}")
        turn_metrics = conv.get("turn_metrics", [])
        token_table = [["Turn", "Mem Prompt", "Mem Completion", "Mem Total",
                        "No-Mem Prompt", "No-Mem Completion", "No-Mem Total"]]
        for tm in turn_metrics:
            te = tm.get("token_efficiency", {})
            token_table.append([
                tm["turn"],
                te.get("memory_prompt_tokens", 0),
                te.get("memory_completion_tokens", 0),
                te.get("memory_tokens", 0),
                te.get("no_memory_prompt_tokens", 0),
                te.get("no_memory_completion_tokens", 0),
                te.get("no_memory_tokens", 0),
            ])
        lines.append(tabulate(token_table, headers="firstrow", tablefmt="github"))
        lines.append("")

    # --- Detailed Turn Analysis ---
    lines.append("## 5. Detailed Turn Analysis (Sample)")
    lines.append("")
    # Show first 3 conversations in detail
    for conv in results[:3]:
        lines.append(f"### {conv['conversation_name']}")
        lines.append(f"*{conv.get('description', '')}*")
        lines.append("")
        for tm in conv.get("turn_metrics", []):
            lines.append(f"**Turn {tm['turn']}**: {tm['query']}")
            if tm.get("expected_recall"):
                lines.append(f"- Expected recall: `{tm['expected_recall']}`")
            lines.append(f"- Memory relevance: {tm.get('relevance', 0):.2f}")
            lines.append(f"- No-memory relevance: {tm.get('no_memory_relevance', 0):.2f}")
            ri = tm.get("route_info", {})
            lines.append(f"- Intent: {ri.get('intent', 'N/A')}, Sources: {ri.get('sources_used', [])}")
            lines.append("")

    report_content = "\n".join(lines)

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    # Also save raw JSON
    json_path = os.path.join(output_dir, f"benchmark_results_{timestamp}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "results": _sanitize(results)}, f, indent=2, ensure_ascii=False)

    print(f"\nReport saved to: {report_path}")
    print(f"Raw data saved to: {json_path}")
    return report_path


def _sanitize(obj):
    """Make object JSON serializable."""
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_sanitize(item) for item in obj]
    elif isinstance(obj, (int, float, str, bool, type(None))):
        return obj
    else:
        return str(obj)


def print_summary(summary: Dict[str, Any]) -> None:
    """Print a formatted summary to console."""
    print("\n" + "=" * 60)
    print("BENCHMARK SUMMARY")
    print("=" * 60)
    print(f"Conversations tested: {summary.get('total_conversations', 0)}")
    print(f"\nResponse Relevance:")
    print(f"  Memory Agent:    {summary.get('avg_memory_relevance', 0):.3f}")
    print(f"  No-Memory Agent: {summary.get('avg_no_memory_relevance', 0):.3f}")
    diff = summary.get('avg_memory_relevance', 0) - summary.get('avg_no_memory_relevance', 0)
    print(f"  Improvement:     {diff:+.3f}")
    print(f"\nContext Utilization: {summary.get('avg_context_utilization', 0):.3f}")
    print(f"\nToken Usage:")
    print(f"  Memory Agent:    {summary.get('total_memory_tokens', 0):,}")
    print(f"  No-Memory Agent: {summary.get('total_no_memory_tokens', 0):,}")
    print(f"\nMemory Hit Rates:")
    for backend, rate in summary.get("avg_hit_rates", {}).items():
        print(f"  {backend:12s}: {rate:.1%}")
    print("=" * 60)

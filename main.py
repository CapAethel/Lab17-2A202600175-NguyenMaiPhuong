"""Main entry point - Interactive multi-memory agent."""
import logging
import sys
from agent.graph import build_memory_agent, run_memory_agent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    """Run the interactive multi-memory agent."""
    print("=" * 60)
    print("  Multi-Memory Agent with LangGraph")
    print("  4 Memory Backends: Buffer | Redis | Episodic | Semantic")
    print("=" * 60)

    # Build agent
    try:
        graph, router, ctx_manager = build_memory_agent()
        print("\n[OK] Agent initialized successfully!")
    except Exception as e:
        print(f"\n[FAIL] Failed to initialize agent: {e}")
        print("  Make sure OPENAI_API_KEY is set in .env file")
        sys.exit(1)

    session_id = "interactive_session"
    print("\nType your messages below (type 'quit' to exit, 'stats' for memory stats):\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        if user_input.lower() == "stats":
            stats = router.get_all_stats(session_id)
            print("\n--- Memory Statistics ---")
            for backend, s in stats.items():
                if backend != "route_log":
                    print(f"  {backend}: {s}")
            print(f"  Context Manager: {ctx_manager.get_stats()}")
            print("-------------------------\n")
            continue

        # Run the agent
        result = run_memory_agent(graph, session_id, user_input)
        response = result.get("response", "No response")
        route_info = result.get("route_info", {})

        print(f"\nAssistant: {response}")
        print(f"  [intent: {route_info.get('intent', '?')} | "
              f"sources: {route_info.get('sources_used', [])} | "
              f"tokens: {result.get('token_usage', {}).get('total_tokens', '?')}]\n")


if __name__ == "__main__":
    main()

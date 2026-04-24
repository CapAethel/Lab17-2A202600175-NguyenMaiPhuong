"""Agent nodes - Individual processing steps for the LangGraph agent."""
import logging
from typing import Any, Dict
from memory.base import MemoryEntry
from memory.memory_router import MemoryRouter
from memory.context_manager import ContextWindowManager

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a helpful AI assistant with multi-memory capabilities.
You have access to different types of memory:
- Short-term buffer: recent conversation context
- Long-term memory: persistent user preferences and facts
- Episodic memory: past experiences and outcomes
- Semantic memory: knowledge retrieved by meaning similarity

Use the provided memory context to give relevant, personalized responses.
If you recall something about the user from memory, mention it naturally.
Always be helpful, accurate, and contextually aware."""


def retrieve_memories(state: Dict[str, Any], router: MemoryRouter) -> Dict[str, Any]:
    """Node: Retrieve relevant memories based on the current query."""
    session_id = state["session_id"]
    query = state["current_query"]

    entries, route_info = router.route_retrieve(session_id, query)

    state["memory_entries"] = entries
    state["route_info"] = route_info
    logger.info("Retrieved %d memory entries for query: %s", len(entries), query[:50])
    return state


def build_context(
    state: Dict[str, Any], context_manager: ContextWindowManager
) -> Dict[str, Any]:
    """Node: Build context window with priority-based fitting."""
    entries = state.get("memory_entries", [])
    query = state["current_query"]

    messages, trim_info = context_manager.build_context_messages(
        entries=entries,
        system_prompt=SYSTEM_PROMPT,
        current_query=query,
    )

    state["messages"] = messages
    state["trim_info"] = trim_info
    return state


def generate_response(state: Dict[str, Any], llm) -> Dict[str, Any]:
    """Node: Generate response using the LLM."""
    messages = state["messages"]

    try:
        response = llm.invoke(messages)
        state["response"] = response.content
        # Track token usage if available
        usage = {}
        if hasattr(response, "response_metadata"):
            token_usage = response.response_metadata.get("token_usage", {})
            usage = {
                "prompt_tokens": token_usage.get("prompt_tokens", 0),
                "completion_tokens": token_usage.get("completion_tokens", 0),
                "total_tokens": token_usage.get("total_tokens", 0),
            }
        state["token_usage"] = usage
    except Exception as e:
        logger.error("LLM generation failed: %s", e)
        state["response"] = f"I apologize, but I encountered an error: {str(e)}"
        state["token_usage"] = {}

    return state


def store_memories(state: Dict[str, Any], router: MemoryRouter) -> Dict[str, Any]:
    """Node: Store the conversation turn in appropriate memory backends."""
    session_id = state["session_id"]
    query = state["current_query"]
    response = state.get("response", "")

    # Store user query
    user_entry = MemoryEntry(content=query, role="user")
    router.route_store(session_id, user_entry, query)

    # Store assistant response
    assistant_entry = MemoryEntry(content=response, role="assistant")
    router.route_store(session_id, assistant_entry, query)

    # Check if this interaction should be stored as an episode
    route_info = state.get("route_info", {})
    if route_info.get("intent") in ("experience", "factual"):
        router.store_episode(
            session_id=session_id,
            situation=f"User asked: {query}",
            action=f"Agent responded about: {route_info.get('intent', 'general')} topic",
            outcome=f"Response: {response[:200]}",
            tags=[route_info.get("intent", "general")],
        )

    state["stored"] = True
    return state


def generate_response_no_memory(state: Dict[str, Any], llm) -> Dict[str, Any]:
    """Node: Generate response WITHOUT memory (for baseline comparison)."""
    query = state["current_query"]
    history = state.get("simple_history", [])

    messages = [{"role": "system", "content": "You are a helpful AI assistant."}]
    # Add recent history (last 4 turns only for basic context)
    for h in history[-4:]:
        messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": query})

    try:
        response = llm.invoke(messages)
        state["response"] = response.content
        usage = {}
        if hasattr(response, "response_metadata"):
            token_usage = response.response_metadata.get("token_usage", {})
            usage = {
                "prompt_tokens": token_usage.get("prompt_tokens", 0),
                "completion_tokens": token_usage.get("completion_tokens", 0),
                "total_tokens": token_usage.get("total_tokens", 0),
            }
        state["token_usage"] = usage
    except Exception as e:
        state["response"] = f"Error: {str(e)}"
        state["token_usage"] = {}

    # Update simple history
    history.append({"role": "user", "content": query})
    history.append({"role": "assistant", "content": state["response"]})
    state["simple_history"] = history

    return state

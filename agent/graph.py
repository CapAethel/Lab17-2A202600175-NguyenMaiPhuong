"""LangGraph agent definition - Multi-memory and no-memory variants.

Builds two LangGraph StateGraphs:
1. Memory Agent: retrieve → build_context → generate → store
2. No-Memory Agent: generate (baseline, no memory retrieval)
"""
import logging
from typing import Any, Dict, List, Optional
from typing_extensions import TypedDict
from functools import partial
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from memory.conversation_buffer import ConversationBufferMemory
from memory.redis_memory import RedisLongTermMemory
from memory.episodic_memory import EpisodicMemory
from memory.semantic_memory import SemanticMemory
from memory.memory_router import MemoryRouter
from memory.context_manager import ContextWindowManager
from agent.nodes import (
    retrieve_memories,
    build_context,
    generate_response,
    store_memories,
    generate_response_no_memory,
)
import config

logger = logging.getLogger(__name__)


class MemoryAgentState(TypedDict, total=False):
    """State schema for the memory agent graph."""
    session_id: str
    current_query: str
    memory_entries: list
    route_info: dict
    messages: list
    trim_info: dict
    response: str
    token_usage: dict
    stored: bool
    simple_history: list


def build_memory_agent(
    model_name: str = None,
    api_key: str = None,
    max_tokens: int = None,
) -> tuple:
    """Build a LangGraph agent with full memory stack.

    Returns:
        - compiled graph
        - MemoryRouter instance (for stats access)
        - ContextWindowManager instance
    """
    model = model_name or config.MODEL_NAME
    key = api_key or config.OPENAI_API_KEY

    # Initialize LLM
    llm = ChatOpenAI(
        model=model,
        api_key=key,
        temperature=0.7,
    )

    # Initialize all memory backends
    buffer = ConversationBufferMemory()
    redis_mem = RedisLongTermMemory()
    episodic = EpisodicMemory()
    semantic = SemanticMemory()

    # Initialize router and context manager
    router = MemoryRouter(buffer, redis_mem, episodic, semantic)
    ctx_manager = ContextWindowManager(max_tokens=max_tokens)

    # Build the graph
    graph = StateGraph(MemoryAgentState)

    # Add nodes with bound dependencies
    graph.add_node("retrieve", partial(retrieve_memories, router=router))
    graph.add_node("build_context", partial(build_context, context_manager=ctx_manager))
    graph.add_node("generate", partial(generate_response, llm=llm))
    graph.add_node("store", partial(store_memories, router=router))

    # Define edges: retrieve → build_context → generate → store → END
    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "build_context")
    graph.add_edge("build_context", "generate")
    graph.add_edge("generate", "store")
    graph.add_edge("store", END)

    compiled = graph.compile()

    logger.info("Memory agent built with model=%s, max_tokens=%d",
                model, ctx_manager.max_tokens)

    return compiled, router, ctx_manager


def build_no_memory_agent(
    model_name: str = None,
    api_key: str = None,
) -> Any:
    """Build a LangGraph agent WITHOUT memory (baseline for benchmarking).

    Returns:
        - compiled graph
    """
    model = model_name or config.MODEL_NAME
    key = api_key or config.OPENAI_API_KEY

    llm = ChatOpenAI(
        model=model,
        api_key=key,
        temperature=0.7,
    )

    graph = StateGraph(MemoryAgentState)

    graph.add_node("generate", partial(generate_response_no_memory, llm=llm))

    graph.set_entry_point("generate")
    graph.add_edge("generate", END)

    compiled = graph.compile()

    logger.info("No-memory baseline agent built with model=%s", model)

    return compiled


def run_memory_agent(
    graph, session_id: str, query: str
) -> Dict[str, Any]:
    """Run the memory agent on a single query.

    Returns the final state with response and metadata.
    """
    initial_state = {
        "session_id": session_id,
        "current_query": query,
        "memory_entries": [],
        "route_info": {},
        "messages": [],
        "trim_info": {},
        "response": "",
        "token_usage": {},
        "stored": False,
    }

    result = graph.invoke(initial_state)
    return result


def run_no_memory_agent(
    graph, session_id: str, query: str, history: List[Dict] = None
) -> Dict[str, Any]:
    """Run the no-memory agent on a single query.

    Returns the final state with response and metadata.
    """
    initial_state = {
        "session_id": session_id,
        "current_query": query,
        "simple_history": history or [],
        "response": "",
        "token_usage": {},
    }

    result = graph.invoke(initial_state)
    return result

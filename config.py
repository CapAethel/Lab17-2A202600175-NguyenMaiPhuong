"""Configuration for multi-memory agent."""
import os
from dotenv import load_dotenv

load_dotenv()

# --- LLM ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

# --- Redis ---
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
REDIS_TTL_SECONDS = 60 * 60 * 24 * 7  # 7 days

# --- ChromaDB ---
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma_db")
CHROMA_COLLECTION_NAME = "semantic_memory"

# --- Episodic ---
EPISODIC_LOG_DIR = os.getenv("EPISODIC_LOG_DIR", "./data/episodic_logs")

# --- Context Window ---
MAX_CONTEXT_TOKENS = int(os.getenv("MAX_CONTEXT_TOKENS", "4096"))
ENCODING_MODEL = "cl100k_base"

# --- Memory Router ---
# Priority levels for context eviction (higher = more important)
PRIORITY_SYSTEM = 4
PRIORITY_SEMANTIC = 3
PRIORITY_EPISODIC = 2
PRIORITY_BUFFER = 1

# --- Conversation Buffer ---
BUFFER_MAX_TURNS = 20

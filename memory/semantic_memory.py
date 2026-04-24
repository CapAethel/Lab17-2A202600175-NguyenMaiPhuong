"""SemanticMemory - ChromaDB-backed vector similarity search.

Stores embeddings of conversation content for semantic retrieval.
Finds contextually relevant memories even without exact keyword matches.
"""
import logging
from typing import Any, Dict, List, Optional
from memory.base import BaseMemory, MemoryEntry
import config

logger = logging.getLogger(__name__)


class SemanticMemory(BaseMemory):
    """ChromaDB-backed semantic memory.

    Uses vector embeddings to store and retrieve memories based on
    semantic similarity. Excellent for finding relevant context even
    when the exact words differ.
    """

    def __init__(self, persist_dir: str = None, collection_name: str = None):
        self.persist_dir = persist_dir or config.CHROMA_PERSIST_DIR
        self.collection_name = collection_name or config.CHROMA_COLLECTION_NAME
        self._client = None
        self._collection = None
        self._hit_count: Dict[str, int] = {}
        self._miss_count: Dict[str, int] = {}
        self._doc_counter: Dict[str, int] = {}
        self._init_chroma()

    def _init_chroma(self):
        """Initialize ChromaDB client and collection."""
        import chromadb
        try:
            self._client = chromadb.PersistentClient(path=self.persist_dir)
            logger.info("ChromaDB PersistentClient initialized at %s", self.persist_dir)
        except Exception as e:
            logger.warning("ChromaDB PersistentClient failed (%s), using EphemeralClient.", e)
            self._client = chromadb.EphemeralClient()

        self._collection = self._client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("ChromaDB collection '%s' ready (%d docs).",
                     self.collection_name, self._collection.count())

    def store(self, session_id: str, entry: MemoryEntry) -> None:
        """Store a memory entry with its embedding."""
        entry.memory_type = "semantic"
        entry.priority = config.PRIORITY_SEMANTIC

        counter = self._doc_counter.get(session_id, 0)
        doc_id = f"{session_id}_{counter}"
        self._doc_counter[session_id] = counter + 1

        try:
            self._collection.add(
                documents=[entry.content],
                metadatas=[{
                    "session_id": session_id,
                    "role": entry.role,
                    "timestamp": entry.timestamp,
                    "memory_type": "semantic",
                }],
                ids=[doc_id],
            )
        except Exception as e:
            logger.error("ChromaDB store failed: %s", e)

    def retrieve(self, session_id: str, query: str = "", top_k: int = 5) -> List[MemoryEntry]:
        """Retrieve semantically similar memories.

        Uses cosine similarity to find the most relevant stored memories.
        Filters by session_id to keep memories scoped.
        """
        if not query:
            # Without a query, return recent entries for this session
            try:
                results = self._collection.get(
                    where={"session_id": session_id},
                    limit=top_k,
                )
                entries = self._parse_chroma_results(results, is_get=True)
            except Exception:
                entries = []
        else:
            try:
                results = self._collection.query(
                    query_texts=[query],
                    n_results=top_k,
                    where={"session_id": session_id},
                )
                entries = self._parse_chroma_results(results, is_get=False)
            except Exception as e:
                logger.warning("ChromaDB query failed: %s", e)
                entries = []

        if entries:
            self._hit_count[session_id] = self._hit_count.get(session_id, 0) + 1
        else:
            self._miss_count[session_id] = self._miss_count.get(session_id, 0) + 1

        return entries

    def _parse_chroma_results(self, results: Dict, is_get: bool = False) -> List[MemoryEntry]:
        """Parse ChromaDB results into MemoryEntry objects."""
        entries = []
        if is_get:
            documents = results.get("documents", [])
            metadatas = results.get("metadatas", [])
            for i, doc in enumerate(documents):
                meta = metadatas[i] if i < len(metadatas) else {}
                entries.append(MemoryEntry(
                    content=doc,
                    role=meta.get("role", "user"),
                    timestamp=meta.get("timestamp", ""),
                    memory_type="semantic",
                    priority=config.PRIORITY_SEMANTIC,
                    metadata={"similarity": 1.0},
                ))
        else:
            # Query results have nested lists
            documents = results.get("documents", [[]])[0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]
            for i, doc in enumerate(documents):
                meta = metadatas[i] if i < len(metadatas) else {}
                dist = distances[i] if i < len(distances) else 0.0
                similarity = 1.0 - dist  # cosine distance to similarity
                entries.append(MemoryEntry(
                    content=doc,
                    role=meta.get("role", "user"),
                    timestamp=meta.get("timestamp", ""),
                    memory_type="semantic",
                    priority=config.PRIORITY_SEMANTIC,
                    metadata={"similarity": similarity},
                ))
        return entries

    def clear(self, session_id: str) -> None:
        """Clear semantic memory for a session."""
        try:
            # Get all IDs for this session
            results = self._collection.get(
                where={"session_id": session_id},
            )
            ids = results.get("ids", [])
            if ids:
                self._collection.delete(ids=ids)
        except Exception as e:
            logger.warning("ChromaDB clear failed: %s", e)

    def get_stats(self, session_id: str) -> Dict[str, Any]:
        """Get semantic memory statistics."""
        count = 0
        try:
            results = self._collection.get(where={"session_id": session_id})
            count = len(results.get("ids", []))
        except Exception:
            pass

        hits = self._hit_count.get(session_id, 0)
        misses = self._miss_count.get(session_id, 0)
        total = hits + misses
        return {
            "type": "semantic_chroma",
            "entry_count": count,
            "total_collection_size": self._collection.count(),
            "hit_count": hits,
            "miss_count": misses,
            "hit_rate": hits / total if total > 0 else 0.0,
        }

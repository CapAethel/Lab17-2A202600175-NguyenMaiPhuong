# Lab17 - Multi-Memory Agent with LangGraph

**Student**: 2A202600175 - Nguyễn Mai Phương

## Mục tiêu

Build multi-memory agent với LangGraph, gồm full memory stack và benchmark report so sánh agent có/không memory trên 10 multi-turn conversations.

## Architecture

```
User Query → Memory Router → [Buffer | Redis | Episodic | Semantic]
                                        ↓
                              Context Window Manager
                                        ↓
                              LangGraph Agent (LLM)
                                        ↓
                              Response + Memory Store
```

### 4 Memory Backends

| Backend | Type | Storage | Use Case |
|---------|------|---------|----------|
| **ConversationBuffer** | Short-term | In-memory (deque) | Recent conversation turns |
| **Redis Memory** | Long-term | Redis / fallback dict | User preferences, facts |
| **Episodic Memory** | Experience | JSON files | Past experiences (situation→action→outcome) |
| **Semantic Memory** | Knowledge | ChromaDB vectors | Similarity-based retrieval |

### Memory Router

Phân loại query intent dựa trên keyword matching:
- **preference**: user preferences, likes/dislikes → Redis long-term
- **experience**: past experiences, what happened → Episodic
- **factual**: facts, definitions, how-to → Semantic
- **general**: fallback → Buffer + Semantic

### Context Window Management

4-level priority hierarchy cho eviction:
1. **SYSTEM (P4)**: System prompts - never evicted
2. **SEMANTIC (P3)**: Semantically relevant memories - evicted last
3. **EPISODIC (P2)**: Past experience entries - evicted second
4. **BUFFER (P1)**: Recent conversation turns - evicted first

Auto-trim khi gần token limit, sử dụng `tiktoken` để đếm tokens.

## Project Structure

```
├── config.py                 # Configuration & environment variables
├── main.py                   # Interactive agent CLI
├── benchmark_main.py         # Run benchmark suite
├── memory/
│   ├── base.py               # Abstract base class + MemoryEntry
│   ├── conversation_buffer.py # Short-term buffer (deque)
│   ├── redis_memory.py       # Long-term Redis memory
│   ├── episodic_memory.py    # JSON episodic logging
│   ├── semantic_memory.py    # ChromaDB semantic search
│   ├── memory_router.py      # Intent-based memory routing
│   └── context_manager.py    # Token management & eviction
├── agent/
│   ├── nodes.py              # LangGraph node functions
│   └── graph.py              # StateGraph definitions
├── benchmark/
│   ├── conversations.py      # 10 test conversations
│   ├── metrics.py            # Metric calculations
│   ├── runner.py             # Benchmark execution
│   └── report.py             # Report generation
└── data/
    ├── episodic_logs/        # Episodic memory storage
    └── chroma_db/            # ChromaDB persistent storage
```

## Setup & Usage

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and set your OPENAI_API_KEY
```

### 3. Run interactive agent

```bash
python main.py
```

### 4. Run benchmark

```bash
python benchmark_main.py
```

## Benchmark

So sánh 2 agent trên 10 multi-turn conversations:
- **Memory Agent**: Full 4-backend memory stack + LangGraph
- **No-Memory Agent**: Baseline, chỉ có simple history (4 turns gần nhất)

### Metrics
- **Response Relevance**: Keyword matching với expected recall
- **Context Utilization**: Source diversity + retention efficiency
- **Token Efficiency**: So sánh token usage giữa 2 agent
- **Memory Hit Rate**: Per-backend hit/miss tracking

### 10 Test Conversations
1. User Preferences Recall
2. Factual Context Continuity
3. Experience-Based Recall
4. Shopping Assistant (Mixed Memory)
5. Technical Deep Dive
6. Travel Planning (Preference + Experience)
7. Study Session (Progressive Context)
8. Project Management (Multi-Context)
9. Health Tracking (Personal Context)
10. Long Context Stress Test

## Deliverables

- [x] GitHub repo với full source code
- [x] 4 memory backends implemented
- [x] Memory Router với intent classification
- [x] Context Window Manager với priority-based eviction
- [x] LangGraph agent (memory + no-memory variants)
- [x] Benchmark suite (10 conversations)
- [ ] Benchmark report (run `python benchmark_main.py` to generate)
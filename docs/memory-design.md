# Memory design

| Tier | What it holds | Storage | Lifetime | Written by | Read by |
|---|---|---|---|---|---|
| **1. Working memory** | Current goal, steps done this session, the last 4 tool results | Python object (`WorkingMemory`) | One session | The agent loop after each tool call | Rendered into the system prompt every turn |
| **2. Session memory** | Conversation history, user preferences, task progress, rolling summary | SQLite (`results/memory.db`: `messages`, `prefs`, `tasks`, `summaries`) | Across sessions | `chat()`, the `save_preference` and `update_task` tools, compaction | Upfront context at session start + the last 8 messages verbatim |
| **3. Long-term memory** | Durable facts about the user ("chose the HSA Saver plan") | Chroma collection `long_term_memory` (vector) | Persistent | `end_session()`: an LLM extracts ≤ 6 facts, each starting with "User" | Upfront (top 8) + the `recall_memory` tool (semantic search, score ≥ 0.30) |
| **Knowledge (RAG)** | Company handbook | Chroma collection `knowledge_base` + keyword index | Persistent (re-ingest on change) | `KnowledgeBase.ingest()` | The `search_knowledge` tool |

## Hybrid context strategy
- **Upfront loading** gives the model what it almost always needs: who the user is, their preferences, open tasks and a summary of earlier sessions. It's small (about 1.5–2.5k chars) and avoids a tool call for "what's on my to-do list?". In the demo, session 3's last question was answered with **no tool calls**.
- **Just-in-time retrieval** happens through tools only when needed. Policy facts always come from `search_knowledge` with citations, and older or less-used memories come from `recall_memory`. That keeps the prompt small and fresh.

## Context optimization

| Technique | Where | Effect in the demo |
|---|---|---|
| **Filtering** | Retrieval: absolute vector floor (0.25) plus a relative cut-off (75% of the best vector or keyword score); recall score ≥ 0.30 | Weak matches are dropped before they reach the prompt; counts are reported per call |
| **Duplicate removal** | Memory writes skip facts with cosine ≥ 0.85 to an existing fact; retrieval drops chunks with Jaccard > 0.8 to an already-kept chunk | Duplicate facts skipped at write time (see the demo log); **0 near-duplicate pairs** left in memory |
| **Compaction** | More than 8 messages: older turns are summarised by the LLM into `summaries` and deleted, keeping the last 4 verbatim. A failed (empty) summary never deletes history | Session 1: 3,364 → 864 chars; session 2: 3,576 → 947 chars (about 74% smaller) |
| **Budgeting** | ≤ 450 retrieved words and ≤ 4 chunks per search; working memory keeps only 4 tool results; prompt caching on the static system prompt | Prompt size stays flat as sessions accumulate |

## Privacy and quality notes
- Memories are scoped by `user` in every query (`where={"user": ...}`).
- Policy numbers are **not** stored as personal memories. They always come from the handbook, so a policy change can't leave stale numbers in memory.
- In production: add a TTL and a "forget me" endpoint, and encrypt the stores at rest.

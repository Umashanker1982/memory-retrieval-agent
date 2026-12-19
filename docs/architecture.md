# Architecture: memory tiers and retrieval pipeline

```mermaid
flowchart TB
    U[User message] --> A["Atlas agent loop<br/>(Claude, tool use)"]
    subgraph Upfront["UPFRONT context: loaded at every session start"]
      P["Preferences"] --- T["Task progress"] --- S["Rolling summary<br/>(compacted history)"] --- LT0["Top long-term memories"]
    end
    Upfront --> A
    subgraph T1["Tier 1: Working memory (RAM, per session)"]
      WM["goal · steps done · last 4 tool results (bounded deque)"]
    end
    WM <--> A
    subgraph T2["Tier 2: Session memory (SQLite results/memory.db)"]
      H["messages"]; PR["prefs"]; TK["tasks"]; SU["summaries"]
    end
    A <--> H
    H -- "> 8 messages → LLM compaction (keep last 4)" --> SU
    subgraph T3["Tier 3: Long-term memory (Chroma, cosine, MiniLM-L6-v2)"]
      LTM[("long_term_memory<br/>user facts · dedup ≥ 0.85")]
    end
    A -- "end_session(): LLM extracts durable facts" --> LTM
    A -- "JIT tool: recall_memory" --> LTM
    subgraph RAG["Retrieval pipeline (JIT tool: search_knowledge)"]
      Q[query] --> V["vector search (Chroma)"] & K["keyword search (BM25)"]
      V & K --> F["Reciprocal Rank Fusion"] --> FL["relevance filter<br/>(absolute + relative)"] --> D["de-duplicate (Jaccard > 0.8)"] --> B["context budget (≤ 450 words, ≤ 4 chunks)"] --> C["[S1]…[Sn] with source › section"]
    end
    KBD[("knowledge_base collection<br/>15 chunks from kb/*.md")] --> V
    A -- "search_knowledge" --> Q
    C --> A
    A --> R["Answer with citations [S1] and [memory]"]
```

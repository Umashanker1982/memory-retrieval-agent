# Multi-Tier Memory & Retrieval Agent ("Atlas")

Module 8 lab, AI Agentic Engineering & FDE course. **Author: Umashanker.**

Atlas helps an employee through a **multi-session relocation and benefits task**. It combines three memory tiers (working, session, long-term) with a hybrid RAG pipeline (Chroma vectors plus BM25, fused with RRF) and context optimization (filtering, deduplication, compaction). Built with the Anthropic SDK (Claude) and Chroma.

| Requirement | Implementation |
|---|---|
| 1. Working memory | [memagent/working.py](memagent/working.py): goal, steps, the last 4 tool outputs |
| 2. Session memory | [memagent/session.py](memagent/session.py): SQLite history, preferences, task progress, rolling summary |
| 3. Long-term memory | [memagent/longterm.py](memagent/longterm.py): Chroma vector store of user facts, deduplicated |
| 4. Retrieval: semantic search, ranking, source attribution | [memagent/retrieval.py](memagent/retrieval.py): `[S1] file › section` citations |
| 5. Hybrid retrieval strategy | Upfront context + just-in-time tools ([agent.py](memagent/agent.py)) |
| 6. Context optimization | Filtering, deduplication, compaction, budgets ([memory design](docs/memory-design.md)) |
| 7. Memory evaluation | [evaluate.py](evaluate.py) → [results/metrics.md](results/metrics.md) |
| Architecture diagram | [docs/architecture.md](docs/architecture.md) |
| Retrieval pipeline (chunking, embedding, ranking, attribution) | [docs/retrieval-pipeline.md](docs/retrieval-pipeline.md) |
| Multi-session sample | [results/multi_session_demo.md](results/multi_session_demo.md) |

## Results (real run, 19 Dec 2026)

| Metric | Result |
|---|---|
| Retrieval hit@3 / MRR (15 labelled queries, hybrid) | **100% / 0.92** |
| Long-term memory recall (8 key facts about the user) | **8/8**, with 0 near-duplicate memories |
| Response consistency (same question, two fresh sessions) | **4/4 consistent, 8/8 correct** |
| Compaction | 3,364 → 864 and 3,576 → 947 characters of history (about 74% smaller) |
| Continuity | Session 3 recalled the move date, family, plan choice and open tasks from earlier sessions |

## Run
```bash
pip install -r requirements.txt     # downloads the MiniLM embedding model on first run (~80 MB)
cp .env.example .env                 # ANTHROPIC_API_KEY
python demo.py                       # 3 sessions → results/multi_session_demo.md
python evaluate.py                   # metrics → results/metrics.md
```
The knowledge base in `kb/` is a fictional company handbook.

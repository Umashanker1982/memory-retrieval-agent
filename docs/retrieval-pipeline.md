# Retrieval pipeline

1. **Chunking** (`chunk_markdown`): documents are split on `##` headings, so each chunk is one policy topic. Sections longer than about 120 words are split into windows with a **1-sentence overlap**. Each chunk is prefixed with `Document > Section:` so the text carries its own context. The result is 15 chunks from 4 documents.
2. **Embedding:** `all-MiniLM-L6-v2` (384 dimensions, ONNX, runs locally through Chroma's default embedding function), with cosine distance in Chroma's HNSW index. No external embedding API is needed.
3. **Hybrid search:**
   - **Vector search:** the top 8 by cosine similarity, which handles paraphrases ("money for kids' daycare" finds Dependent Care FSA).
   - **Keyword search:** BM25 (k1 = 1.2, b = 0.75) over the same chunks, which handles exact terms (dollar amounts, "Atlas Movers", "HSA").
   - **Reciprocal Rank Fusion** (k = 60) merges the two rankings.
4. **Ranking and filtering:** absolute and relative relevance cut-offs, near-duplicate removal, then a context budget of ≤ 4 chunks and ≤ 450 words.
5. **Source attribution:** each chunk is labelled `[S1]…[Sn]` with `file › section`. The model must cite the labels, and the UI and demo show the sources for each turn. Memory-based statements are tagged `[memory]`.

**Measured** ([results/metrics.md](../results/metrics.md)):

| Measure | Result |
|---|---|
| hit@3 | **100%** (vector and hybrid) |
| hit@1 | 86.7% |
| MRR | 0.92 |
| Keyword-only search | Weakest (hit@3 86.7%) |
| LLM-judged context precision | 44% |

Context precision is low because in a 15-chunk handbook most questions have exactly one right chunk, while the pipeline returns up to 4. **Next step:** an LLM or cross-encoder reranker, with `k` chosen dynamically.

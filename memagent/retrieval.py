"""Retrieval pipeline: hybrid semantic + keyword search, rank fusion, filtering, de-duplication,
and context budgeting, with a source label on every chunk.

  query ─┬─ vector search (Chroma, cosine)  ─┐
         └─ keyword search (BM25-style)      ─┴─ Reciprocal Rank Fusion ─> relevance filter
            ─> de-duplicate near-identical chunks ─> token budget ─> [S1]..[Sn] with sources
"""
import math, re
from collections import Counter
from .longterm import KnowledgeBase, MemoryStore

MIN_VECTOR_SCORE = 0.25   # relevance filter: drop weak semantic matches unless keyword search also found them
MAX_CONTEXT_WORDS = 450
RELATIVE = 0.75          # keep a chunk only if it scores >= 75% of the best match on vector OR keyword   # context budget for retrieved knowledge per tool call
STOP = set("the a an of to and or for in on at is are be with by as it this that your you my our we do does how what when".split())


def _tok(t): return [w for w in re.findall(r"[a-z0-9$]+", t.lower()) if w not in STOP]


def keyword_search(chunks, query, k=8):
    q = _tok(query); N = len(chunks); avg = sum(len(_tok(c["text"])) for c in chunks) / max(N, 1)
    df = Counter(w for c in chunks for w in set(_tok(c["text"])))
    scored = []
    for c in chunks:
        tf = Counter(_tok(c["text"])); L = sum(tf.values())
        s = sum(math.log(1 + (N - df[w] + 0.5) / (df[w] + 0.5)) * tf[w] * 2.2 / (tf[w] + 1.2 * (0.25 + 0.75 * L / avg)) for w in q if w in tf)
        if s > 0:
            scored.append({**c, "bm25": round(s, 2)})
    return sorted(scored, key=lambda x: -x["bm25"])[:k]


def _jaccard(a, b):
    A, B = set(_tok(a)), set(_tok(b)); return len(A & B) / max(len(A | B), 1)


def hybrid_search(kb: KnowledgeBase, query: str, k: int = 4) -> dict:
    vec = kb.vector_search(query, k=8)
    kw = keyword_search(kb.all_chunks(), query, k=8)
    fused = {}
    for rank, r in enumerate(vec):
        fused.setdefault(r["id"], {**r, "rrf": 0, "vector_score": r["score"]})["rrf"] += 1 / (60 + rank)
    for rank, r in enumerate(kw):
        e = fused.setdefault(r["id"], {**r, "rrf": 0, "vector_score": 0.0}); e["rrf"] += 1 / (60 + rank); e["bm25"] = r["bm25"]
    ranked = sorted(fused.values(), key=lambda x: -x["rrf"])
    kept, dropped, words = [], {"low_relevance": 0, "duplicate": 0, "budget": 0}, 0
    top_v = max((r.get("vector_score", 0) for r in ranked), default=0)
    top_b = max((r.get("bm25", 0) for r in ranked), default=0)
    for r in ranked:
        v, b = r.get("vector_score", 0), r.get("bm25", 0)
        # relevance filter: absolute floor + relative cut-off against the best match of either retriever
        if v < MIN_VECTOR_SCORE and not b or (v < RELATIVE * top_v and b < RELATIVE * top_b):
            dropped["low_relevance"] += 1; continue
        if any(_jaccard(r["text"], x["text"]) > 0.8 for x in kept):
            dropped["duplicate"] += 1; continue
        n = len(r["text"].split())
        if words + n > MAX_CONTEXT_WORDS or len(kept) >= k:
            dropped["budget"] += 1; continue
        kept.append(r); words += n
    return {"results": [{"ref": f"S{i+1}", "id": r["id"], "source": r["source"], "text": r["text"],
                         "vector_score": r.get("vector_score"), "bm25": r.get("bm25"), "rrf": round(r["rrf"], 4)} for i, r in enumerate(kept)],
            "dropped": dropped, "context_words": words}


def format_for_prompt(res: dict) -> str:
    return "\n".join(f"[{r['ref']}] ({r['source']}) {r['text']}" for r in res["results"]) or "No relevant documents found."


def recall(mem: MemoryStore, user: str, query: str, k: int = 4, min_score: float = 0.30) -> list[dict]:
    return [m for m in mem.search(user, query, k) if m["score"] >= min_score]

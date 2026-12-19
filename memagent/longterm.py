"""Tier 3 - LONG-TERM MEMORY (vector store) and the KNOWLEDGE BASE used for RAG. Both use Chroma with the
all-MiniLM-L6-v2 embedding model (384-d, runs locally).

- MemoryStore: durable facts about the user ("moving to Austin on 2027-02-01"), extracted at the end of
  each session. Near-duplicates (cosine similarity >= 0.85) are not stored twice (memory quality).
- KnowledgeBase: company documents chunked by heading (~120 words, 1-sentence overlap) with metadata
  {source, section, chunk_id} for source attribution.
"""
import hashlib, re, time
from pathlib import Path
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

ROOT = Path(__file__).resolve().parent.parent
EF = DefaultEmbeddingFunction()
_client = chromadb.PersistentClient(path=str(ROOT / "results" / "chroma"))
DUP_THRESHOLD = 0.85


class MemoryStore:
    def __init__(self):
        self.col = _client.get_or_create_collection("long_term_memory", embedding_function=EF, metadata={"hnsw:space": "cosine"})

    def add(self, user: str, fact: str, kind: str = "fact", session: str = "") -> str:
        hit = self.col.query(query_texts=[fact], n_results=1, where={"user": user}) if self.col.count() else None
        if hit and hit["ids"][0] and 1 - hit["distances"][0][0] >= DUP_THRESHOLD:
            return "duplicate_skipped"
        fid = hashlib.sha1(f"{user}:{fact}".encode()).hexdigest()[:12]
        self.col.add(ids=[fid], documents=[fact], metadatas=[{"user": user, "kind": kind, "session": session, "ts": time.time()}])
        return "stored"

    def search(self, user: str, query: str, k: int = 5) -> list[dict]:
        if not self.col.count():
            return []
        r = self.col.query(query_texts=[query], n_results=min(k, self.col.count()), where={"user": user})
        return [{"text": d, "score": round(1 - dist, 3), "source": f"memory:{m['session'] or 'profile'}"}
                for d, dist, m in zip(r["documents"][0], r["distances"][0], r["metadatas"][0])]

    def all(self, user: str) -> list[str]:
        return self.col.get(where={"user": user})["documents"]


def chunk_markdown(text: str, source: str, max_words: int = 120) -> list[dict]:
    """Split on '## ' headings; long sections are split into ~max_words windows with 1-sentence overlap."""
    title = text.splitlines()[0].lstrip("# ").strip()
    out, idx = [], 0
    for sec in re.split(r"\n(?=## )", text):
        lines = sec.strip().splitlines()
        heading = lines[0].lstrip("# ").strip()
        body = " ".join(l for l in lines[1:] if l.strip())
        if not body:
            continue
        sents = re.split(r"(?<=[.!?])\s+", body); cur = []
        for s in sents + [None]:
            if s is None or (cur and len(" ".join(cur + [s]).split()) > max_words):
                if cur:
                    idx += 1
                    out.append({"id": f"{source}#{idx}", "text": f"{title} > {heading}: " + " ".join(cur),
                                "meta": {"source": source, "section": heading, "chunk_id": idx}})
                cur = cur[-1:] if s else []
            if s:
                cur.append(s)
    return out


class KnowledgeBase:
    def __init__(self):
        self.col = _client.get_or_create_collection("knowledge_base", embedding_function=EF, metadata={"hnsw:space": "cosine"})

    def ingest(self, folder: Path) -> int:
        n = 0
        for f in sorted(folder.glob("*.md")):
            ch = chunk_markdown(f.read_text(encoding="utf-8"), f.name)
            self.col.upsert(ids=[c["id"] for c in ch], documents=[c["text"] for c in ch], metadatas=[c["meta"] for c in ch])
            n += len(ch)
        return n

    def vector_search(self, query: str, k: int = 8) -> list[dict]:
        r = self.col.query(query_texts=[query], n_results=min(k, self.col.count()))
        return [{"id": i, "text": d, "score": round(1 - dist, 3), "source": f"{m['source']} › {m['section']}"}
                for i, d, dist, m in zip(r["ids"][0], r["documents"][0], r["distances"][0], r["metadatas"][0])]

    def all_chunks(self) -> list[dict]:
        g = self.col.get()
        return [{"id": i, "text": d, "source": f"{m['source']} › {m['section']}"} for i, d, m in zip(g["ids"], g["documents"], g["metadatas"])]

"""Memory & retrieval evaluation -> results/metrics.md, results/metrics.json
1. Retrieval accuracy: 15 labelled queries; hit@1, hit@3, MRR for vector-only, keyword-only and hybrid.
2. Context relevance: LLM judge grades each chunk the hybrid pipeline returns (precision of retrieved context).
3. Memory quality: can the 8 key facts about Priya be recalled from long-term memory? + duplicate rate.
4. Response consistency: 4 questions asked in two fresh sessions; judge checks both answers agree and are correct.
Run demo.py first (it builds the memory)."""
import json, itertools, pathlib, warnings
warnings.filterwarnings("ignore")
from memagent.longterm import KnowledgeBase, MemoryStore, EF
from memagent.retrieval import hybrid_search, keyword_search, recall
from memagent.agent import MemoryAgent
from memagent.llm import complete_json, JUDGE_MODEL

kb, mem = KnowledgeBase(), MemoryStore()
LABELLED = [
    ("how much is the relocation lump sum with a family", "Relocation allowance"),
    ("when do I get paid the relocation money", "Relocation allowance"),
    ("who packs and ships my furniture", "Moving company"),
    ("how many nights of hotel while I find a place", "Temporary housing"),
    ("do I have to pay back relocation if I quit", "Repayment"),
    ("do I need director approval to relocate", "Eligibility"),
    ("deadline to change benefits after moving", "Enrollment window"),
    ("cheapest medical plan for a family", "Medical plans"),
    ("pre-tax money for daycare", "Dependent care"),
    ("are my doctors covered in a new state", "Moving to a new state"),
    ("extra days off for moving", "Moving days"),
    ("how many PTO days do I get per year", "Accrual"),
    ("ship my work laptop to new address", "Shipping equipment during a move"),
    ("money for a desk and chair at home", "Home office stipend"),
    ("address of the Austin office and parking", "Austin office"),
]


def ranks(results, section):
    for i, r in enumerate(results):
        if section in r["source"]:
            return i + 1
    return None


def summarize(rs):
    n = len(rs); return {"hit@1": round(sum(r == 1 for r in rs) / n, 3), "hit@3": round(sum(r is not None and r <= 3 for r in rs) / n, 3),
                         "MRR": round(sum(1 / r for r in rs if r) / n, 3)}


out = {}
chunks = kb.all_chunks()
vec = [ranks(kb.vector_search(q, 8), s) for q, s in LABELLED]
kw = [ranks(keyword_search(chunks, q, 8), s) for q, s in LABELLED]
hy = [ranks(hybrid_search(kb, q, k=4)["results"], s) for q, s in LABELLED]
out["retrieval"] = {"vector_only": summarize(vec), "keyword_only": summarize(kw), "hybrid_rrf": summarize(hy), "n_queries": len(LABELLED)}
print("retrieval", out["retrieval"])

# 2. context relevance (LLM judge, one call per query)
rel = []
for q, _ in LABELLED[:10]:
    res = hybrid_search(kb, q)["results"]
    j = complete_json(f"Question: {q}\nFor each passage, answer 1 if it helps answer the question, else 0.\n" +
                      "\n".join(f"{r['ref']}: {r['text']}" for r in res) + '\nJSON: {"S1":1,...}', model=JUDGE_MODEL)
    rel += [int(v) for v in (j.values() if isinstance(j, dict) else [])]
out["context_relevance"] = {"chunks_judged": len(rel), "precision": round(sum(rel) / max(len(rel), 1), 3)}
print("relevance", out["context_relevance"])

# 3. memory quality
EXPECTED = ["Priya is relocating from Chicago to Austin", "moving with husband and two children", "start date February 1, 2027",
            "prefers short bullet-point answers", "chose the HSA Saver medical plan", "needs daycare / dependent care",
            "needs in-network doctors in Texas", "wants relocation tasks tracked"]
found = []
for e in EXPECTED:
    hits = recall(mem, "priya", e, k=3)
    found.append({"expected": e, "best_match": hits[0]["text"] if hits else None, "score": hits[0]["score"] if hits else 0})
j = complete_json("For each item, does best_match contain or clearly imply the expected fact (paraphrases count)? JSON list of 1/0 in order.\n" + json.dumps(found), model=JUDGE_MODEL)
ok = [int(x) for x in j] if isinstance(j, list) else []
for f, v in zip(found, ok): f["match"] = v
allm = mem.col.get(where={"user": "priya"}, include=["embeddings", "documents"])
import numpy as np
E = np.array(allm["embeddings"]); E = E / np.linalg.norm(E, axis=1, keepdims=True)
sims = [float(E[i] @ E[k]) for i, k in itertools.combinations(range(len(E)), 2)]
out["memory_quality"] = {"facts_stored": len(E), "expected_facts_recalled": f"{sum(ok)}/{len(EXPECTED)}", "recall": round(sum(ok) / len(EXPECTED), 3),
                         "near_duplicate_pairs(>=0.85)": sum(s >= 0.85 for s in sims), "details": found}
print("memory", {k: v for k, v in out["memory_quality"].items() if k != "details"})

# 4. response consistency
QS = [("What is my relocation allowance?", "$12,000"), ("Which medical plan did I choose?", "HSA Saver"),
      ("When do I start in Austin?", "February 1, 2027"), ("How many extra moving days do I get?", "2")]
cons = []
for q, truth in QS:
    a1, a2 = MemoryAgent("priya").chat(q), MemoryAgent("priya").chat(q)
    v = complete_json(f"Question: {q}\nExpected fact: {truth}\nAnswer A: {a1}\nAnswer B: {a2}\n"
                      'Rules: an answer is correct if it states the expected fact (wording and extra detail do not matter). '
                      '"consistent" is true if A and B state the same key facts, even with different wording.\n'
                      '{"a_correct":true/false,"b_correct":true/false,"consistent":true/false}', model=JUDGE_MODEL)
    cons.append({"q": q, "truth": truth, **v, "a": a1[:200], "b": a2[:200]})
out["response_consistency"] = {"questions": len(QS), "consistent": sum(bool(c.get("consistent")) for c in cons),
                               "correct_answers": sum(bool(c.get("a_correct")) + bool(c.get("b_correct")) for c in cons), "of": 2 * len(QS), "details": cons}
print("consistency", {k: v for k, v in out["response_consistency"].items() if k != "details"})
pathlib.Path("results/metrics.json").write_text(json.dumps(out, indent=2))

r = out["retrieval"]; m = out["memory_quality"]; c = out["response_consistency"]
md = ["# Memory & retrieval metrics", "", "## 1. Retrieval accuracy (15 labelled queries, 15 chunks)", "",
      "| Method | hit@1 | hit@3 | MRR |", "|---|---|---|---|"] + [f"| {k} | {v['hit@1']} | {v['hit@3']} | {v['MRR']} |" for k, v in r.items() if isinstance(v, dict)] + [
      "", f"## 2. Context relevance\nLLM-judged precision of the chunks returned by the hybrid pipeline: **{out['context_relevance']['precision']:.0%}** ({out['context_relevance']['chunks_judged']} chunks).", "",
      "## 3. Memory quality", "", f"- Facts in long-term memory: {m['facts_stored']}", f"- Expected facts recalled: **{m['expected_facts_recalled']}**",
      f"- Near-duplicate pairs (cosine ≥ 0.85) remaining: {m['near_duplicate_pairs(>=0.85)']}", "", "| Expected fact | Best recalled memory | Score | Match |", "|---|---|---|---|"] + [
      f"| {d['expected']} | {d['best_match']} | {d['score']} | {'✅' if d.get('match') else '❌'} |" for d in m["details"]] + [
      "", "## 4. Response consistency (same question in two fresh sessions)", "", f"Consistent: **{c['consistent']}/{c['questions']}** · correct answers: **{c['correct_answers']}/{c['of']}**", "",
      "| Question | Truth | A correct | B correct | Consistent |", "|---|---|---|---|---|"] + [f"| {d['q']} | {d['truth']} | {d.get('a_correct')} | {d.get('b_correct')} | {d.get('consistent')} |" for d in c["details"]]
pathlib.Path("results/metrics.md").write_text("\n".join(md) + "\n")

"""Three sessions with the same user on different "days". Each session is a NEW agent object (fresh working
memory), so continuity can only come from session memory and long-term memory. Writes results/multi_session_demo.md."""
import json, shutil, pathlib, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path("results")
for p in [R / "memory.db", R / "chroma"]:
    shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink(missing_ok=True)
from memagent.longterm import KnowledgeBase
from memagent.agent import MemoryAgent

print("ingested chunks:", KnowledgeBase().ingest(pathlib.Path("kb")))
SESSIONS = {
    "Session 1 (Monday): planning the move": [
        "Hi, I'm Priya. The company asked me to relocate from Chicago to the Austin office. I'm moving with my husband and our two kids, and my start date in Austin is February 1, 2027.",
        "How much relocation money will I get, and when is it paid?",
        "Please keep your answers short and in bullet points from now on. Track my relocation tasks for me.",
    ],
    "Session 2 (Wednesday): benefits": [
        "Back again. Since I'm moving states, do I need to redo my benefits, and by when?",
        "Which medical plan would be cheaper for my family, and is there help with daycare costs?",
        "I'll go with the HSA Saver plan. Mark that decision.",
    ],
    "Session 3 (next week): wrap-up": [
        "What's my relocation allowance again, and what's still left on my to-do list?",
        "How many moving days do I get and how should I get my laptop shipped?",
        "Remind me which medical plan I chose and why.",
    ],
}
md = ["# Multi-session interaction demo", "", "User **Priya** talks to Atlas in three separate sessions. Each session creates a **new agent instance** (working memory empty); continuity comes only from session memory (SQLite) and long-term memory (Chroma).", ""]
metrics = []
for title, turns in SESSIONS.items():
    agent = MemoryAgent("priya")
    md += [f"## {title}", "", "<details><summary>Upfront context loaded at session start</summary>", "", "```", agent.upfront_context(), "```", "</details>", ""]
    for t in turns:
        a = agent.chat(t)
        tr = agent.trace[-1]
        md += [f"**Priya:** {t}", "", f"**Atlas:** {a}", "",
               f"<sub>tools: {', '.join(tr['tools']) or 'none (answered from upfront context)'} · sources: {'; '.join(tr['sources']) or '-'}"
               f"{' · filtered: ' + json.dumps(tr['dropped']) if tr['dropped'] else ''}</sub>", ""]
        print(f"[{title[:9]}] tools={len(tr['tools'])} sources={len(tr['sources'])}")
    end = agent.end_session()
    md += ["**End of session: memory consolidation**", ""] + [f"- `{s}`: {f}" for f, s in end["facts"]]
    if end["compaction"]:
        c = end["compaction"]
        md.append(f"- Compaction: {c['compacted_messages']} older messages summarised ({c['chars_before']} → {c['chars_after']} chars)")
    md.append("")
    metrics.append({"session": title, "turns": len(turns), "facts": end["facts"], "compaction": end["compaction"], "trace": agent.trace})
(R / "multi_session_demo.md").write_text("\n".join(md))
(R / "demo_trace.json").write_text(json.dumps(metrics, indent=2, default=str))
print("done")

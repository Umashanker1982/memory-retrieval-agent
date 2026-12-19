"""The memory & retrieval agent.

Hybrid context strategy:
  UPFRONT (at session start, always loaded): user preferences, open tasks, rolling session summary,
           and the top long-term memories about the user.
  JUST-IN-TIME (tools the model calls when needed): search_knowledge (RAG over company docs),
           recall_memory (semantic search over long-term memory), save_preference, update_task.
At session end, durable facts are extracted from the conversation into long-term memory (deduplicated),
and the session history is compacted when it grows.
"""
import json, uuid
from .llm import client, MODEL, complete_json
from .working import WorkingMemory
from .session import SessionStore
from .longterm import MemoryStore, KnowledgeBase
from .retrieval import hybrid_search, format_for_prompt, recall

TOOLS = [
    {"name": "search_knowledge", "description": "Search the company handbook (relocation, benefits, PTO, equipment). Returns chunks labelled [S1], [S2]... with sources. Cite the labels you use.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "recall_memory", "description": "Search long-term memory about this user (facts from earlier sessions) when the upfront context doesn't have what you need.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "save_preference", "description": "Save a user preference (e.g. communication style, preferred plan).",
     "input_schema": {"type": "object", "properties": {"key": {"type": "string"}, "value": {"type": "string"}}, "required": ["key", "value"]}},
    {"name": "update_task", "description": "Create or update a tracked task for the user (status: todo, in_progress, done).",
     "input_schema": {"type": "object", "properties": {"task": {"type": "string"}, "status": {"type": "string", "enum": ["todo", "in_progress", "done"]}, "note": {"type": "string"}}, "required": ["task", "status"]}},
]

SYSTEM = """You are Atlas, an HR relocation and benefits assistant for employees of Northwind Supply (a fictional company).
You help with multi-session tasks such as relocating and re-enrolling in benefits.
- Use the <upfront_context> first; call recall_memory only if you need older details not shown there.
- For any policy fact, call search_knowledge and cite sources like [S1] (relocation-policy.md › Relocation allowance). Never state a policy number without a citation.
- Track multi-step work with update_task; save stable preferences with save_preference.
- Be concise (max ~120 words) unless the user asks for detail. Follow the user's stated preferences."""


class MemoryAgent:
    def __init__(self, user: str):
        self.user, self.session_id = user, f"s-{uuid.uuid4().hex[:6]}"
        self.sessions, self.mem, self.kb = SessionStore(), MemoryStore(), KnowledgeBase()
        self.wm = WorkingMemory()
        self.trace = []   # per-turn record of tools, sources and context size (for the demo/metrics)

    # ---------- upfront context ----------
    def upfront_context(self) -> str:
        prefs = self.sessions.prefs(self.user)
        tasks = self.sessions.tasks(self.user)
        facts = self.mem.all(self.user)[:8]
        return ("<upfront_context>\n"
                f"Preferences: {json.dumps(prefs) if prefs else 'none'}\n"
                f"Open tasks: {json.dumps([t for t in tasks if t['status'] != 'done']) if tasks else 'none'}\n"
                f"Completed tasks: {json.dumps([t['task'] for t in tasks if t['status'] == 'done'])}\n"
                f"Summary of earlier conversations: {self.sessions.summary(self.user) or 'none'}\n"
                "Long-term memories:\n" + ("\n".join(f"- {f} [memory]" for f in facts) or "- none") +
                "\n</upfront_context>")

    # ---------- tools ----------
    def _run_tool(self, name, args) -> str:
        if name == "search_knowledge":
            res = hybrid_search(self.kb, args["query"])
            self.wm.record_tool(name, args["query"], ", ".join(r["source"] for r in res["results"]))
            self._turn["sources"] += [f"[{r['ref']}] {r['source']}" for r in res["results"]]
            self._turn["dropped"] = res["dropped"]
            return format_for_prompt(res)
        if name == "recall_memory":
            hits = recall(self.mem, self.user, args["query"])
            self.wm.record_tool(name, args["query"], f"{len(hits)} memories")
            self._turn["sources"] += ["[memory] " + h["text"][:60] for h in hits]
            return "\n".join(f"- {h['text']} (score {h['score']}, {h['source']})" for h in hits) or "No matching memories."
        if name == "save_preference":
            self.sessions.set_pref(self.user, args["key"], args["value"]); return "saved"
        if name == "update_task":
            self.sessions.set_task(self.user, args["task"], args["status"], args.get("note", "")); self.wm.steps_done.append(f"{args['task']} -> {args['status']}"); return "updated"
        return "unknown tool"

    # ---------- one user turn ----------
    def chat(self, text: str) -> str:
        self._turn = {"user": text, "tools": [], "sources": [], "dropped": None}
        if not self.wm.goal:
            self.wm.goal = text[:120]
        self.sessions.add(self.user, self.session_id, "user", text)
        history = self.sessions.history(self.user)[-8:]   # recent verbatim turns (older ones live in the summary)
        system = [{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}},
                  {"type": "text", "text": self.upfront_context() + "\n" + self.wm.render()}]
        messages = [dict(m) for m in history]
        for _ in range(6):
            r = client.messages.create(model=MODEL, max_tokens=2500, system=system, tools=TOOLS, messages=messages)
            messages.append({"role": "assistant", "content": r.content})
            uses = [b for b in r.content if b.type == "tool_use"]
            if not uses:
                break
            results = []
            for u in uses:
                self._turn["tools"].append(f"{u.name}({json.dumps(u.input)[:70]})")
                results.append({"type": "tool_result", "tool_use_id": u.id, "content": self._run_tool(u.name, u.input)})
            messages.append({"role": "user", "content": results})
        answer = "".join(b.text for b in r.content if b.type == "text").strip()
        self.sessions.add(self.user, self.session_id, "assistant", answer)
        self._turn["answer"] = answer
        self._turn["upfront_chars"] = len(self.upfront_context())
        self.trace.append(self._turn)
        return answer

    # ---------- end of session: consolidate memory ----------
    def end_session(self) -> dict:
        convo = "\n".join(f"{m['role']}: {m['content']}" for m in self.sessions.history(self.user)[-12:])
        facts = complete_json("Extract durable facts about the USER from this conversation that would be useful in future sessions "
                              "(life situation, dates, decisions and choices they made, preferences). Do NOT include company policy facts "
                              "(amounts, rules) - those come from the handbook. Each fact must start with 'User'. "
                              f'Return a JSON list of at most 6 short strings.\n\n{convo}')
        facts = [f for f in (facts if isinstance(facts, list) else []) if isinstance(f, str) and f.startswith("User")]
        stored = [(f, self.mem.add(self.user, f, session=self.session_id)) for f in facts]
        compaction = self.sessions.compact(self.user)
        return {"facts": stored, "compaction": compaction}

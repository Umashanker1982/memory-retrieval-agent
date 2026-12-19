"""Tier 2 - SESSION MEMORY: conversation history, user preferences and task progress, persisted in SQLite
so they survive between interactions. Includes context COMPACTION: when a session's history grows past
COMPACT_AFTER messages, older turns are summarised by the LLM and replaced by the summary."""
import json, sqlite3, time
from pathlib import Path
from .llm import complete

DB = Path(__file__).resolve().parent.parent / "results" / "memory.db"
COMPACT_AFTER = 8      # messages kept verbatim before compaction kicks in
KEEP_RECENT = 4        # messages kept verbatim after compaction


class SessionStore:
    def __init__(self, db: Path = DB):
        db.parent.mkdir(exist_ok=True)
        self.con = sqlite3.connect(db)
        self.con.executescript("""
        CREATE TABLE IF NOT EXISTS messages (user TEXT, session TEXT, ts REAL, role TEXT, content TEXT);
        CREATE TABLE IF NOT EXISTS summaries (user TEXT PRIMARY KEY, summary TEXT, updated REAL);
        CREATE TABLE IF NOT EXISTS prefs (user TEXT, key TEXT, value TEXT, PRIMARY KEY(user, key));
        CREATE TABLE IF NOT EXISTS tasks (user TEXT, task TEXT, status TEXT, note TEXT, updated REAL, PRIMARY KEY(user, task));""")

    # --- conversation history ---
    def add(self, user, session, role, content):
        self.con.execute("INSERT INTO messages VALUES (?,?,?,?,?)", (user, session, time.time(), role, content)); self.con.commit()

    def history(self, user) -> list[dict]:
        return [{"role": r, "content": c} for r, c in self.con.execute("SELECT role, content FROM messages WHERE user=? ORDER BY ts", (user,))]

    def summary(self, user) -> str:
        r = self.con.execute("SELECT summary FROM summaries WHERE user=?", (user,)).fetchone()
        return r[0] if r else ""

    def compact(self, user) -> dict | None:
        """Summarise everything except the last KEEP_RECENT messages into the rolling summary."""
        rows = self.con.execute("SELECT rowid, role, content FROM messages WHERE user=? ORDER BY ts", (user,)).fetchall()
        if len(rows) <= COMPACT_AFTER:
            return None
        old, before = rows[:-KEEP_RECENT], self.summary(user)
        text = "\n".join(f"{r}: {c}" for _, r, c in old)
        new = complete(f"Existing summary:\n{before or '(none)'}\n\nNew conversation to fold in:\n{text}\n\n"
                       "Write an updated summary in at most 120 words: decisions made, facts about the user, open tasks. No filler.", max_tokens=4000)
        if len(new.strip()) < 40:   # never delete history if the summary failed
            return {"compacted_messages": 0, "chars_before": len(text), "chars_after": len(before), "skipped": "empty summary"}
        self.con.execute("INSERT OR REPLACE INTO summaries VALUES (?,?,?)", (user, new, time.time()))
        self.con.executemany("DELETE FROM messages WHERE rowid=?", [(rid,) for rid, _, _ in old]); self.con.commit()
        return {"compacted_messages": len(old), "chars_before": len(text) + len(before), "chars_after": len(new)}

    # --- preferences and task progress ---
    def set_pref(self, user, key, value):
        self.con.execute("INSERT OR REPLACE INTO prefs VALUES (?,?,?)", (user, key, value)); self.con.commit()

    def prefs(self, user) -> dict:
        return dict(self.con.execute("SELECT key, value FROM prefs WHERE user=?", (user,)).fetchall())

    def set_task(self, user, task, status, note=""):
        self.con.execute("INSERT OR REPLACE INTO tasks VALUES (?,?,?,?,?)", (user, task, status, note, time.time())); self.con.commit()

    def tasks(self, user) -> list[dict]:
        return [{"task": t, "status": s, "note": n} for t, s, n in self.con.execute("SELECT task, status, note FROM tasks WHERE user=? ORDER BY updated", (user,))]

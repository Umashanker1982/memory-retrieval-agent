import os, json, re
from pathlib import Path
import anthropic
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
client = anthropic.Anthropic(base_url=os.environ.get("ANTHROPIC_BASE_URL") or None, default_headers={"accept-encoding": "identity"})


def complete(prompt: str, system: str = "", max_tokens: int = 1500, model: str | None = None) -> str:
    r = client.messages.create(model=model or MODEL, max_tokens=max_tokens, system=system or "You are precise.", messages=[{"role": "user", "content": prompt}])
    return "".join(b.text for b in r.content if b.type == "text").strip()


def complete_json(prompt: str, system: str = "", model: str | None = None) -> dict | list:
    txt = complete(prompt + "\n\nReturn ONLY valid JSON, no prose.", system, max_tokens=4000, model=model)
    m = re.search(r"(\{.*\}|\[.*\])", txt, re.S)
    return json.loads(m.group(1)) if m else {}

JUDGE_MODEL = os.environ.get("JUDGE_MODEL", "claude-sonnet-5-5")  # stronger model for evaluation judgements

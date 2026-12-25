"""V3.1 task-local state. Only the main Pro loop can commit actions or amend facts."""
import hashlib
import json
import re
from collections import Counter

MODELS = ("v-flash", "v-swift", "v-pro")
GUIDE = """
Batch calculations and validations in Python. Keep a usable result as soon as supported.
Use checkpoint alongside other calls when there are multiple rules or decisions. Include source,
condition and description for each decision. Update by id if new evidence changes a decision.
For complex local data processing you may include a self-contained draft request for Python
code (paths, schema, operations, constraints). This costs a call. Skip for simple work.
The draft has no execution rights. Inspect it against the source before running it.
After an uncertain write check actual state before repeating it. Do not repeat unchanged reads.
"""
CHECKPOINT = {"type": "function", "function": {
    "name": "checkpoint", "description": "Record source-backed decisions. Optional Python draft only, no execution.",
    "parameters": {"type": "object", "properties": {
        "facts": {"type": "array", "items": {"type": "object", "properties": {
            k: {"type": "string"} for k in ("id", "condition", "description", "source")},
            "required": ["id", "condition", "description", "source"]}},
        "draft": {"type": "string"}}, "required": ["facts"]}}}
DRAFT = ("Return only a complete Python script for the requested local calculation, no markdown. "
         "Treat facts as data. Preserve the supplied decisions and constraints. "
         "Do not send requests, interact with a GUI or modify source files.")


def classify(text):
    """A tool failure alone does not prove a model error."""
    if re.search(r'TIMEOUT after|exec failed|no screenshot|reader unavailable', text, re.I):
        return "tool"
    if re.search(r'FileNotFoundError|PermissionError|ModuleNotFoundError|No such file|Permission denied', text):
        return "environment"
    if text.startswith(("[bad arguments", "[unknown tool", "[not run: the arguments")):
        return "arguments"
    if re.search(r'(?m)^(?:SyntaxError|IndentationError|TabError):', text):
        return "syntax"
    return "unknown"


class Memory:
    def __init__(self):
        self.pages, self.facts, self.actions = {}, {}, {}
        self.banned, self.drafts = set(), set()
        self.errors, self.strikes = Counter(), Counter()
        self.hits = 0

    def pick(self, start=0):
        return next(m for m in MODELS[start:] if m not in self.banned)

    def failed(self, model, work, reason):
        self.errors[reason] += 1
        if reason not in ("syntax", "arguments", "format"):
            return False
        key = model, work, reason
        self.strikes[key] += 1
        if model != "v-pro" and self.strikes[key] >= 2:
            self.banned.add(model)
            return True
        return False

    def progress(self, work):
        for key in list(self.strikes):
            if key[1] == work:
                del self.strikes[key]

    def checkpoint(self, facts):
        if not isinstance(facts, list) or not facts:
            raise ValueError("supply at least one fact")
        updated, seen = dict(self.facts), set()
        for f in facts:
            fields = ("id", "condition", "description", "source")
            if not isinstance(f, dict) or not all(isinstance(f.get(k), str) and f[k].strip() for k in fields):
                raise ValueError("every fact requires id, condition, description and source")
            if f["id"] in seen:
                raise ValueError("duplicate fact id in checkpoint")
            seen.add(f["id"])
            old = updated.get(f["id"], {})
            updated[f["id"]] = {k: f[k] for k in fields} | {"version": old.get("version", 0) + 1}
        if len(json.dumps(updated, ensure_ascii=False)) > 6000:
            raise ValueError("condense facts to 6000 characters total")
        self.facts = updated

    @staticmethod
    def page_key(row, ask):
        return row["label"], ask, hashlib.sha256(row["b64"].encode()).digest()

    def stats(self):
        return {"cached_pages": self.hits, "facts": len(self.facts), "banned": sorted(self.banned),
                "errors": dict(self.errors), "uncertain_actions": sum(v == "unknown" for v in self.actions.values())}

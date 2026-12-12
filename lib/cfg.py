"""Find and read a project's .house-style.json (opt-in marker). Stdlib only."""

import json
from pathlib import Path

NAME = ".house-style.json"
ROOT = Path(__file__).resolve().parent.parent
AGY_KEYS = ("conversationId", "workspacePaths", "toolCall", "lastUserInput", "invocationNum")


def is_antigravity(data):
    return isinstance(data, dict) and any(k in data for k in AGY_KEYS)


def hook_cwd(data, default="."):
    ws = data.get("workspacePaths") if isinstance(data, dict) else None
    return (data.get("cwd") if isinstance(data, dict) else None) or (ws[0] if ws else None) or default


def find(start):
    p = Path(start).resolve()
    for d in [p, *p.parents]:
        f = d / NAME
        if f.is_file():
            return f
    return None


def load(start):
    f = find(start)
    if not f:
        return None
    try:
        return {**json.loads(f.read_text()), "_dir": str(f.parent)}
    except (OSError, ValueError):
        return {"_dir": str(f.parent)}

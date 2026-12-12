#!/usr/bin/env python3
"""PreToolUse (Edit|Write|MultiEdit): block writes that break house-style, so Claude self-corrects.
Only active inside a project that opted in with .house-style.json."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import cfg
import checks


def new_text(tool_input):
    for key in ("content", "Content", "CodeContent", "new_string", "Replacement", "ReplacementContent"):
        if key in tool_input:
            return tool_input[key]
    edits = tool_input.get("edits") or tool_input.get("Edits") or tool_input.get("ReplacementChunks") or []
    return "\n".join(e.get("new_string") or e.get("Replacement") or e.get("ReplacementContent") or "" for e in edits)


def target_path(tool_input):
    return tool_input.get("file_path") or tool_input.get("Path") or tool_input.get("TargetFile") or ""


def main():
    try:
        data = json.load(sys.stdin)
        agy = cfg.is_antigravity(data)
        ti = data.get("toolCall", {}).get("args", {}) if agy else data.get("tool_input", {})
        path = target_path(ti)
        if not path or not cfg.find(Path(path).parent):
            if agy:
                print(json.dumps({"decision": "allow"}))
            return 0
        found = checks.check(path, new_text(ti))
    except Exception:  # a broken guard must never block work
        return 0
    if found:
        msg = checks.format_violations(path, found)
        if agy:
            print(json.dumps({"decision": "deny", "reason": msg}))
            return 0
        print(msg, file=sys.stderr)
        return 2
    if agy:
        print(json.dumps({"decision": "allow"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())

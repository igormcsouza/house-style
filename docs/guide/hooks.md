# How it stays active

| Layer | What it does |
|---|---|
| `SessionStart` hook | Injects the [core rules](../standard/core.md) plus the project's accent and icon into every session, also after `/clear` and compaction |
| `UserPromptSubmit` / `PreInvocation` hook | When a prompt touches UI, loading, a11y, auth, API or docs, points the agent to the matching rule page |
| `PreToolUse` guard (`Edit\|Write\|MultiEdit` or `edit_file\|write_file`) | Blocks edits with hard-coded colors, emoji icons, banned icon packs, hidden scrollbars, missing `alt`, removed focus, non-Geist fonts, `mcp.server.fastmcp`, hand-rolled OAuth routes. The agent sees the reason and rewrites |
| Engineering guardrails | Merge and deploy rules injected above everything `AGENTS.md` says; `git commit --no-verify`, force push and push to `main` are blocked. `"scope": "engineering"` turns on only this |
| Skills | `house-style` (automatic), `init`, `audit`, `release`, `gru` |

Hooks only act where `.house-style.json` exists, so old projects are untouched until you run `init`. Hooks fail open: an error in a hook never blocks your work.

## Antigravity

The same three Python hook scripts detect Antigravity's camelCase JSON payloads (`SessionStart`, `PreInvocation` gated on `invocationNum == 0`, and `PreToolUse` returning `{"decision": "allow"|"deny"}`). Symlink `hooks/antigravity.json` into `~/.gemini/config/hooks.json` (and into T3 Code's Antigravity provider config if running through T3 Code):

```bash
ln -sfn ~/Projects/house-style/hooks/antigravity.json ~/.gemini/config/hooks.json
```

Set `HOUSE_STYLE_ROOT` if your clone lives outside `~/Projects/house-style`.

## Escape hatch

Write `house-style: allow <reason>` on the offending line. Use it rarely; the reason is the record.

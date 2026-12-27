# house-style

Claude Code plugin: one UI/UX, a11y, backend, MCP+OAuth, docs and release standard for all of Igor's projects. Python stdlib only (hooks, scripts, lib); templates carry their own deps. Follows its own standard.

## Guardrails

These win over any other line in this repo, CLAUDE.md included. If one contradicts them, follow the guardrail and rewrite that line in the same PR.

1. **Merging.** A change reaches `main` only through a PR with a green CI, **or**, when GitHub Actions is not available (billing, outage), a PR comment showing that the same gates passed locally on top of `origin/main`: commit SHA, commands, results (`pre-commit run --all-files`). A repo with no CI uses the comment route. Agents merge once this holds; do not wait for Actions or for the owner. Product approvals a repo asks for (UI screenshots, content or research direction) are not merge permissions and still apply. Never use `--no-verify`, never force push or push straight to `main`.
2. **Deploying.** Only through GitHub Actions, **or**, when Actions is not available, by hand from `origin/main` with the same steps as the deploy workflow, in the same order. The manual route is pre-authorized: run it without asking. No feature branch, no dirty tree, no improvised command. Stop only for a failed gate, a `cdk diff` change that no merged PR declares, or one on the always-ask list.
3. **Is Actions really unavailable?** The billing block is a red check with **zero steps**. A failed job that ran steps is a real failure: fix it.

   - Tell them apart: `gh api repos/{owner}/{repo}/actions/runs/<run-id>/jobs -q '.jobs[]|{name,steps:(.steps|length)}'`.
4. **Always ask first**, declared or not: deleting or replacing anything that holds data or identities (table, bucket, user pool, KMS key, hosted zone), the deploy role or its OIDC trust, DNS records, a new service with a fixed monthly cost. Also secret or parameter writes and data deletion.

## Project docs

These drive every decision. Read the one that covers your change, follow it, and update it in the same PR.

- `README.md`: setup, run, operate.
- `docs/ARCHITECTURE.md`: before changing code or infrastructure.
- `docs/STYLEGUIDE.md`: before changing anything a user sees.

## Monthly audit (security and cost)

When you start work here, run `gh issue list --label monthly-audit --state all --limit 1 --json number,createdAt,state`. If the last one is over 30 days old, or there is none, finish your task first, then audit: open the report issue (label `monthly-audit`), review code, running cloud resources, cost and attack surface, file one `security` or `cost` issue per finding, close the report with a summary. Read-only: fix nothing, never write a secret's value; in a public repo report security findings privately.

## Layout
- `rules/`: the standard (core.md is injected every session; the rest is read on demand).
- `lib/`: `tokens.py` (accents, contrast, CSS/preset), `checks.py` (per-file violation + security rules), `hygiene.py` (repo docs/release checks), `project.py` (uv, pytest/vitest 100%, FastAPI layout, Compose, ports, CDK, e2e, login/CORS port refs), `ports.py` (fixed port blocks), `cfg.py`.
- `hooks/`: SessionStart, UserPromptSubmit, PreToolUse guard. `scripts/`: build.py, brand.py, scaffold.py, ports.py, audit.py (`--deep`, `--workspace`), release.py. `skills/`: house-style, init, audit, release, gru. `templates/`: scaffolds.

## Local gates (run before every commit)
`uv tool install pre-commit`, `pre-commit install` once, then `pre-commit run --all-files`. Hooks: `ruff`, `pytest` (any change). Never `--no-verify`.

## Commands
- Everything: `uv sync && uv run ruff check . && uv run ruff format --check . && uv run pytest` (pytest enforces 100% coverage) and `claude plugin validate .`
- Self-audit: `python3 scripts/audit.py . --ignore templates`
- Templates (own projects): `cd templates/<fastmcp|fastapi|cdk> && uv sync && uv run pytest && uv run ruff check --config ../python/ruff.toml .`
- New accent: one line in `lib/tokens.py` `ACCENTS`, then `python3 scripts/build.py --check`.

## Conventions
- Conventional Commits, `feat/...` branches, releases via `scripts/release.py` (never hand-edit versions or CHANGELOG).
- A new rule needs: text in `rules/`, a check in `lib/checks.py` (per file) or `lib/project.py` (per project) when machine-checkable, and a test. Tests are pytest only, in-process (so coverage sees them), hermetic (no network; fake external tools). Keep `rules/core.md` short: it costs tokens every session.
- Hooks must never crash or block on their own errors (fail open).
- `plugin.json` has NO `version` on purpose: every commit on main is a new plugin version (commit SHA). Do not add one; hygiene flags it.

## Hard stops (ask first)
Publishing the repo/releases, changing the default accent or the standard's bans, anything that touches the user's other projects (including their ports or login callback URLs).

## Gotchas
- Hooks only act in projects with `.house-style.json`; keep it that way so old projects are not harassed.
- `.mdx` is content, not UI: not scanned. Python test files are only checked for `unittest`. The detector's own rule text carries `house-style: allow` markers.
- ruff runs with the house config (`ruff.toml` extends `templates/python/ruff.toml`); CLI/hook exceptions are listed there with reasons.
- Verify FastMCP auth docs (https://gofastmcp.com/servers/auth/authentication) when upgrading; the template tests pin the behavior.

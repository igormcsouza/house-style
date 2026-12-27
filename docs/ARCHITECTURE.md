# Architecture

- **Layout:** `rules/` is the standard (`core.md` and `templates/guardrails.md` are injected each session, the rest read on demand), `lib/` checks, `hooks/` the plugin entry points, `scripts/` the CLIs, `skills/`, `templates/`.
- **No runtime dependencies:** hooks, scripts and lib are stdlib only so they run on any machine.
- **Opt-in:** hooks act only where `.house-style.json` exists; `"scope": "engineering"` enables guardrails without UI rules.
- **Fail open:** a hook that errors never blocks work.
- **Releases:** no `version` in `plugin.json`; every commit on `main` is a new plugin version.
- **CI/CD:** `ci.yml` on pull requests, `docs.yml` publishes the docs site from `main`.
- **Testing:** pytest, in-process and hermetic, 100% coverage.

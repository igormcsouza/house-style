# Gru (task routing)

`/house-style:gru [plan | threads | review | models] <request>`

Routes subtasks to the **cheapest capable model** across all enabled T3 Code providers instead of running every keystroke on a flagship model.

## Modes

- **Subsessions (`delegate_task`, default)**: the main session plans, delegates independent subtasks (in parallel when possible), and verifies/integrates the results.
- **Top-level threads (`t3_thread_launch` / `create_threads`)**: only used when you explicitly ask for standalone threads/cards (or run `/house-style:gru threads <request>`).

## Routing tiers

1. **Tier 0 (optional, Qwen)**: boilerplate, mechanical refactors, simple tests — used **only** when `orchestrator_capabilities(search="qwen")` finds an enabled provider with a Qwen model; otherwise falls back automatically to Tier 1.
2. **Tier 1 (`claude-haiku-5-5` / `gemini-4-hydrogen`)**: trivial edits, config tweaks, fast read-only Q&A, diff/log summaries.
3. **Tier 2 (`claude-sonnet-5-5` / `gemini-4-carbon`)**: standard feature implementation, bug fixes, test suites, moderate refactors.
4. **Tier 3 (`gemini-4-neon`)**: UI/UX & frontend architecture, large-context codebase research, complex debugging, cross-family review of Claude code.
5. **Tier 4 (`claude-opus-5-5` / `claude-fable-5-2`)**: architecture, gnarly concurrency/security bugs, critical reviews (`opus`), and long-form docs/RFCs (`fable`).

## Worktrees & handoff briefs

- Read-only subtasks and single coding tasks share the checkout (`isolation: "shared"`).
- Parallel coding subtasks (2+ writers) always run with `isolation: "worktree"` so agents never collide on files or the git index.
- Every child starts with zero parent history, so Gru passes a self-contained brief (Goal, Scope & files, Context & constraints without secrets, Verification command, Expected return).

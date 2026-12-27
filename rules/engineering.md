# Engineering standard

The rules in the project's `AGENTS.md` guardrails block (`templates/guardrails.md`), in full. They win over anything else a repo says.

## Pipelines and local gates

| Stage | Runs | Target |
|---|---|---|
| Before every commit (local) | **Every gate**: lint, format, typecheck, unit tests with coverage, build, e2e, smoke, `cdk synth` | as long as it takes |
| Pull request CI | Quick gates only: lint, format, typecheck, unit tests (build only if fast) | < 5 min |
| Push to `main` (CD) | Deploy only. No tests, e2e or smoke | < 5 min |
| PR preview | Manual `workflow_dispatch` only | on demand |

Why: private-repo CI minutes are paid and developer machines are not; agents run the hooks every time; a slow pipeline invites skipping it.

`.pre-commit-config.yaml` at the root (`uv tool install pre-commit`, `pre-commit install`):
- `repo: local`, `language: system`, `pass_filenames: false`; the entry is the command a human would run.
- Fast hooks first, e2e and smoke last. Path-scope every hook with `files:`.
- Hooks that start a docker stack use their own compose project and ports and tear down in a `trap`.
- Broken hook: fix it in the same PR. Never `--no-verify`.
- A repo with nothing to run still has the file, with the checks it does have (whitespace, secrets, docs build).

PR CI: `pull_request` only, one job per sub-project gated on changed paths, running `pre-commit run <hook-id> --all-files` so local and CI cannot drift. Cache dependencies, set `timeout-minutes` and a cancelling `concurrency` group.

CD: push to `main` plus `workflow_dispatch` (not `workflow_run`). Deploy only what changed; fall back to a full deploy when the last successful deploy cannot be found. A client job `needs` its backend job. No `cdk bootstrap` per run; commit `cdk.context.json`; build once.

`AGENTS.md` and `README.md` each have a "Local gates (run before every commit)" section: setup commands, a table of hook id, what it runs and which paths trigger it.

## When Actions cannot run

Not a stop condition: the gates already ran locally. A billing block shows as **failed** checks after about 2 s with zero steps and the annotation "The job was not started because recent account payments have failed or your spending limit needs to be increased".

```bash
gh pr checks <PR>
gh api repos/<org>/<repo>/actions/runs/<run-id>/jobs -q '.jobs[] | select(.conclusion=="failure") | {name, steps: (.steps|length), id}'
gh api repos/<org>/<repo>/check-runs/<job-id>/annotations -q '.[].message'
```

Merge without CI:
1. Rebase on `origin/main`, then `pre-commit run --all-files` (and any pre-merge target).
2. PR comment: "Actions blocked; local gates passed" with commit SHA, commands, results.
3. Merge. If a required status check blocks the button, an agent with admin rights may `gh pr merge --squash --admin` after step 2 and say so; never edit protection rules.

Manual deploy, pre-authorized for the commit you merged (it overrides a repo's own "do not touch live infrastructure" line for that commit only):
1. `git fetch && git checkout main && git reset --hard origin/main` on a clean tree (never discard someone's work: use a fresh clone if dirty).
2. `pre-commit run --all-files` passes.
3. Run the deploy workflow's steps in order; the workflow is the source of truth. Local AWS profile replaces the OIDC step. Read variables with `gh api repos/<org>/<repo>/actions/variables/<X>`; secrets come from the owner's password manager.
4. CDK: `cdk diff` with the same `-c` context, check it (below), then `cdk deploy --require-approval never`.
5. Verify: stack `UPDATE_COMPLETE`, `curl` the site and a health route, clean cold start in the logs.
6. Run whatever CD does after deploy (OTA publish, tags, cache invalidation, migrations).
7. Record it on the PR with the SHA.

### Reading the diff
- A PR that changes infrastructure lists "Infra changes" in its body (each resource added, changed, replaced, deleted, IAM included), or "None".
- Deploy without asking when the diff is only asset hashes or what merged PRs declare.
- Stop and ask on anything undeclared (check your own `-c` values first).
- **Always ask:** deleting or replacing anything that holds data or identities (table, bucket, user pool, KMS key, hosted zone), the deploy role or its OIDC trust, DNS records, a new service with a fixed monthly cost. Secret or parameter writes, data deletion and force push are never covered by the manual route.

## Project docs

| File | Holds |
|---|---|
| `AGENTS.md` | Guardrails block, commands, workflow, hard stops, index of every other doc |
| `README.md` | For people: what it is, setup, run, deploy, operate |
| `docs/ARCHITECTURE.md` | Decisions and reasons: layout, data, auth, integrations, infra, CI/CD, testing |
| `docs/STYLEGUIDE.md` | Look, copy, behavior: tokens, components, states, wording, accessibility. No UI: API names, errors, CLI output, doc wording |

No `CLAUDE.md`: Claude Code (2.1.281+), Codex and Antigravity read `AGENTS.md` itself, and a `CLAUDE.md` hides it. Follow the docs instead of deciding again; a PR that changes a decision updates the doc. A doc `AGENTS.md` does not link does not drive decisions. Existing project: write down what the code does today ("reason not recorded" when unknown), and rename an equivalent doc instead of adding a second.

## Monthly audit

About once a month per project, read-only (only `describe`/`get`/`list` on the cloud, no load tests). Each audit leaves one report issue labelled `monthly-audit`; its date is the record. Open it first so two agents do not audit at once (`gh label create monthly-audit`, title `Monthly audit YYYY-MM`). An open one older than 2 days can be taken over.

1. Code: vulnerable dependencies, secrets in repo or history, auth and ownership on every route, input validation, personal data in logs, drift from `docs/ARCHITECTURE.md`.
2. Cloud as it runs: `cdk diff` and drift detection, 30 days of errors and throttles, unused resources, log groups without expiry, tables and buckets without recovery.
3. Cost: last full months per service for the `project` tag (`aws ce get-cost-and-usage`), explain jumps, budget alert, CI minutes.
4. Attack surface: public buckets and URLs, routes without authorizer, rate limits and a cost cap, wide IAM roles, old keys, CORS, headers, TLS, alarms.
5. One issue per finding, labelled `security` or `cost` (search duplicates first): evidence, impact, severity, suggested fix. Never write a secret's value. Public repo: security findings go in a private advisory, not an issue. Live danger: tell the owner now.
6. Close the report with cost, protections in place, issues filed and what could not be checked.

## Adopting it in a repo

One PR: `.house-style.json` (`{"name": "<repo>", "scope": "engineering"}` for guardrails only), the guardrails block near the top of `AGENTS.md`, rewrite or delete every line that contradicts it (grep for "owner", "PO", "hard stop", "CI green", "never push", "deploy"), no `CLAUDE.md`, the four docs, `.pre-commit-config.yaml`, pipelines as above, "Always suggest updating pull request branches" on. `/house-style:audit` must report the standard clean.

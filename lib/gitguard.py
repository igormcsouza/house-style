"""Git commands the engineering guardrails ban (rules/engineering.md). Stdlib only.

ponytail: splits on shell separators and tokenizes each part; aliases, scripts and
`sh -c` strings slip through. A git pre-push hook is the upgrade if that ever matters.
"""

import re
import shlex
import subprocess

ALLOW = "house-style: allow"


def _on_main(cwd):
    try:
        r = subprocess.run(["git", "branch", "--show-current"], cwd=cwd, capture_output=True, text=True)  # noqa: S607
    except OSError:
        return False
    return r.stdout.strip() in ("main", "master")


def _git_args(part):
    """(subcommand, args) of a `git ...` shell segment, else (None, [])."""
    try:
        words = shlex.split(part)
    except ValueError:
        return None, []
    while words and "=" in words[0]:
        words = words[1:]
    if not words or words[0] != "git":
        return None, []
    words = words[1:]
    while words and words[0].startswith("-"):
        words = words[2:] if words[0] in ("-C", "-c") else words[1:]
    return (words[0], words[1:]) if words else (None, [])


def _short(args, letter):
    return any(re.fullmatch(rf"-[a-z]*{letter}[a-z]*", a) for a in args)


def check(command, cwd="."):
    if ALLOW in command:
        return []
    out = []
    for part in re.split(r"&&|\|\||;|\n|\|", command):
        sub, args = _git_args(part)
        if sub in ("commit", "push", "merge") and "--no-verify" in args:
            out.append("--no-verify: fix the failing gate or hook instead")
        elif sub == "commit" and _short([a for a in args if a != "-m"], "n"):
            out.append("git commit -n skips the gates: fix the failing gate or hook instead")
        if sub != "push":
            continue
        refs = [a for a in args if not a.startswith("-")][1:]
        if "--force" in args or _short(args, "f") or any(r.startswith("+") for r in refs):
            out.append("force push: ask the user (guardrail 1)")
        targets = {r.lstrip("+").split(":")[-1].removeprefix("refs/heads/") for r in refs}
        if targets & {"main", "master"} or (not refs and "--tags" not in args and _on_main(cwd)):
            out.append("push to main: open a PR (guardrail 1)")
    return out


def message(found):
    return "house-style guardrails blocked this command:\n- " + "\n- ".join(found)

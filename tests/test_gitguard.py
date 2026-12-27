import json

import gitguard
import guard
import session_start
from conftest import ROOT, git, write


def test_blocks_banned_git_commands(tmp_path):
    for cmd in (
        "git commit --no-verify -m x",
        "git commit -n -m x",
        "git add -A && git commit -anm x",
        "git push -f origin feat/x",
        "git push origin +feat/x",
        "git push --force",
        "git push origin main",
        "cd x; FOO=1 git -C repo push origin HEAD:refs/heads/main",
    ):
        assert gitguard.check(cmd, tmp_path), cmd


def test_allows_normal_git_commands(tmp_path):
    for cmd in (
        "git commit -m 'docs: never use --no-verify'",
        "git push -u origin feat/x",
        "git push --force-with-lease origin feat/x",
        "git push origin v1.0.0",
        "echo git push origin main",
        "git log -n 3",
        "git status 'unbalanced",
        "git push origin main  # house-style: allow first commit",
    ):
        assert gitguard.check(cmd, tmp_path) == [], cmd


def test_bare_push_depends_on_current_branch(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    assert gitguard.check("git push", tmp_path)
    git(tmp_path, "checkout", "-q", "-b", "feat/x")
    assert gitguard.check("git push", tmp_path) == []
    assert gitguard.check("git push", tmp_path / "missing") == []


def test_guard_blocks_bash_only_in_opted_in_projects(tmp_path, stdin, capsys):
    payload = {"cwd": str(tmp_path), "tool_input": {"command": "git push origin main"}}
    stdin(payload)
    assert guard.main() == 0
    write(tmp_path, {".house-style.json": json.dumps({"scope": "engineering"})})
    stdin(payload)
    assert guard.main() == 2
    assert "open a PR" in capsys.readouterr().err


def test_engineering_scope_skips_ui_checks_but_injects_guardrails(tmp_path, stdin, capsys):
    write(tmp_path, {".house-style.json": json.dumps({"scope": "engineering"})})
    stdin({"cwd": str(tmp_path), "tool_input": {"file_path": str(tmp_path / "a.css"), "content": "color: #abc123"}})
    assert guard.main() == 0
    stdin({"cwd": str(tmp_path)})
    assert session_start.main() == 0
    ctx = json.loads(capsys.readouterr().out)["hookSpecificOutput"]["additionalContext"]
    assert "OVERRIDE" in ctx
    assert (ROOT / "templates" / "guardrails.md").read_text() in ctx
    assert "accent=" not in ctx


def test_agents_template_carries_the_guardrails_block():
    block = (ROOT / "templates" / "guardrails.md").read_text().strip()
    assert block in (ROOT / "templates" / "AGENTS.md").read_text()

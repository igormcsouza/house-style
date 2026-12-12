import re

from conftest import ROOT

SKILLS_DIR = ROOT / "skills"


def _frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path} is missing YAML frontmatter"
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    return fields, text


def test_all_skills_have_valid_frontmatter():
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    assert {p.name for p in skill_dirs} >= {"house-style", "init", "audit", "release", "gru"}
    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        assert skill_file.is_file(), f"Missing SKILL.md in {skill_dir}"
        fields, _ = _frontmatter(skill_file)
        assert fields.get("name") == skill_dir.name
        assert fields.get("description")


def test_gru_skill_covers_t3_routing_contract():
    _, text = _frontmatter(SKILLS_DIR / "gru" / "SKILL.md")
    for required in (
        "orchestrator_capabilities",
        "delegate_task",
        "t3_thread_launch",
        "create_threads",
        'isolation: "worktree"',
        "claudeAgent",
        "claudeSoftmedium",
        "antigravity",
        "claude-haiku-5-5",
        "claude-sonnet-5-5",
        "claude-opus-5-5",
        "claude-fable-5-2",
        "gemini-4-hydrogen",
        "gemini-4-carbon",
        "gemini-4-neon",
        'search: "qwen"',
        "Goal:",
        "Verification:",
    ):
        assert required in text, f"skills/gru/SKILL.md missing expected token: {required}"

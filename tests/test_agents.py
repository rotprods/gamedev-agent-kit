"""The definitions of subagents in .claude/agents: names, tools and skills that exist."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
AGENTS = sorted((ROOT / ".claude/agents").glob("*.md"))
TOOLS = {"Read", "Grep", "Glob", "Bash", "WebFetch"}


def header(path):
    lines = path.read_text(encoding="utf-8").split("---")[1].strip().splitlines()
    data = dict(x.split(":", 1) for x in lines if not x.startswith(" "))
    data = {k: v.strip() for k, v in data.items()}
    data["skills"] = [x.strip(" -") for x in lines if x.startswith("  - ")]
    return data


def test_there_are_agents():
    assert AGENTS


@pytest.mark.parametrize("path", AGENTS, ids=lambda p: p.stem)
def test_an_agent_is_well_formed(path):
    data = header(path)
    assert data["name"] == path.stem
    assert data["description"].startswith("Use ")
    assert int(data["maxTurns"]) <= 40
    # They check the work of others, so none has a tool that edits files.
    assert {x.strip() for x in data["tools"].split(",")} <= TOOLS
    for skill in data["skills"]:
        assert (ROOT / ".claude/skills" / skill / "SKILL.md").is_file()
    text = path.read_text(encoding="utf-8")
    assert "NOT EVALUATED" in text and "## You must not" in text

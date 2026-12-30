"""Tests for scripts/sync_docs.py: each check has to be seen failing."""

import json
import os
import shutil
import subprocess

import pytest
import yaml
from test_tools import ROOT, load

LESSON = """---
title: Look first
programs: Blender 5.3, C++20
evidence: measured
date: 2026-12-01
status: active
---

# Look first

## What happened

## Why

## How to avoid it

## How to notice it
"""
COUNT = "<!-- auto:lesson-count --><!-- /auto:lesson-count -->"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A small repository that is in sync."""
    module = load("scripts/sync_docs.py")
    files = {
        "README.md": "| [a-skill](.claude/skills/a-skill/SKILL.md) | x |\n"
        "Skills <!-- auto:skill-count --><!-- /auto:skill-count -->, "
        "tools <!-- auto:tool-count --><!-- /auto:tool-count -->, "
        f"lessons {COUNT}\n<!-- auto:latest-lessons --><!-- /auto:latest-lessons -->\n",
        "README.es.md": f"Hay {COUNT}\n",
        "docs/index.md": f"There are {COUNT}\n<!-- auto:guides --><!-- /auto:guides -->\n",
        "docs/guides/README.md": "<!-- auto:guides-list --><!-- /auto:guides-list -->\n",
        "docs/guides/first.md": "# A guide: the first\n",
        "mkdocs.yml": "nav:\n  - Guides:\n      - Overview: guides/README.md\n"
        "      # <!-- auto:guides-menu --><!-- /auto:guides-menu -->\n  - End: end.md\n",
        "learnings/README.md": f"There are {COUNT}\n<!-- auto:lessons --><!-- /auto:lessons -->\n"
        "<!-- auto:programs --><!-- /auto:programs -->\n",
        "learnings/checking/look.md": LESSON,
        ".claude/skills/a-skill/SKILL.md": "x",
        "docs/tool_registry.json": json.dumps({"mcps": {"m": {"tools": [1, 2]}}}),
        "AGENTS.md": "## What is where\n\n| Folder | x |\n|---|---|\n| `docs`, `learnings` | x |\n",
        "CHANGELOG.md": "x\n",
    }
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def git(*args):
        who = [
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.com",
            "-c",
            "init.defaultBranch=main",
        ]
        subprocess.run(["git", *who, *args], cwd=tmp_path, check=True, capture_output=True)

    # The settings and hooks of the person who runs the tests must not change the result.
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setattr(module, "ROOT", tmp_path)

    def run(*args):
        monkeypatch.setattr("sys.argv", ["sync_docs.py", *args])
        return module.main()

    assert run() == 0
    git("init", "-q")
    git("add", "-A")
    git("commit", "-qm", "x")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    assert run("--check") == 0
    run.root = tmp_path
    return run


def test_it_writes_the_numbers_and_the_links(repo):
    readme = (repo.root / "README.md").read_text()
    assert "Skills <!-- auto:skill-count -->1<" in readme
    assert "tools <!-- auto:tool-count -->2<" in readme
    assert "- [Look first](learnings/checking/look.md)" in readme
    index = (repo.root / "learnings/README.md").read_text()
    assert "| [Look first](checking/look.md) | Blender 5.3, C++20 | measured |" in index
    assert "- **C++:** [look](checking/look.md)" in index


def test_a_new_guide_goes_to_the_menu_and_the_lists(repo, capsys):
    (repo.root / "docs/guides/second.md").write_text("# Another one\n")
    assert repo("--check") == 1
    out = capsys.readouterr().out
    assert "mkdocs.yml: out of date" in out
    assert "CHANGELOG.md: add a line" in out
    (repo.root / "CHANGELOG.md").write_text("a new line\n")
    assert repo() == 0
    menu = yaml.safe_load((repo.root / "mkdocs.yml").read_text())["nav"][0]["Guides"]
    assert menu[1:] == [
        {"A guide: the first": "guides/first.md"},
        {"Another one": "guides/second.md"},
    ]
    assert "- [Another one](guides/second.md)" in (repo.root / "docs/index.md").read_text()
    assert "- [Another one](second.md)" in (repo.root / "docs/guides/README.md").read_text()


def test_new_lesson_without_sync_fails(repo, capsys):
    (repo.root / "learnings/checking/other.md").write_text(LESSON.replace("Look first", "Other"))
    assert repo("--check") == 1
    out = capsys.readouterr().out
    assert "learnings/README.md: out of date" in out
    assert "CHANGELOG.md: add a line" in out


def test_number_changed_by_hand_fails(repo, capsys):
    path = repo.root / "README.es.md"
    path.write_text(path.read_text().replace("-->1<", "-->7<"))
    assert repo("--check") == 1
    assert "README.es.md: out of date" in capsys.readouterr().out
    assert "-->7<" in path.read_text(), "--check must not write"
    assert repo() == 0
    assert "-->1<" in path.read_text()


def test_folder_and_skill_without_a_row_fail(repo, capsys):
    for name in ("extra/file.txt", ".claude/skills/new-one/SKILL.md"):
        path = repo.root / name
        path.parent.mkdir(parents=True)
        path.write_text("x")
    (repo.root / "CHANGELOG.md").write_text("a new line\n")
    assert repo() == 1
    out = capsys.readouterr().out
    assert "the folder 'extra' has no row" in out
    assert "the skill 'new-one' has no row" in out


def test_content_needs_a_line_in_the_changelog(repo, capsys):
    path = repo.root / "learnings/checking/look.md"
    path.write_text(path.read_text() + "\nMore.\n")
    assert repo() == 1
    assert "CHANGELOG.md: add a line" in capsys.readouterr().out
    (repo.root / "CHANGELOG.md").write_text("a new line\n")
    assert repo() == 0


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("evidence: measured", "evidence: sure", "evidence must be one of"),
        ("evidence: measured", "evidence: cited", "there is no link"),
        ("date: 2026-12-01", "date: yesterday", "date must look like"),
        ("status: active", "status:", "'status' is empty"),
        ("# Look first", "# Look", "the heading and the title are different"),
        ("## Why\n", "", "no section 'Why'"),
        ("---\ntitle", "title", "no header"),
    ],
)
def test_incomplete_lessons_fail(repo, capsys, old, new, message):
    (repo.root / "learnings/checking/look.md").write_text(LESSON.replace(old, new, 1))
    assert repo() == 1
    assert message in capsys.readouterr().out


def test_missing_block_and_bad_position_fail(repo, capsys):
    (repo.root / "docs/index.md").write_text("no marks\n")
    path = repo.root / "README.es.md"
    path.write_text(path.read_text().replace("Hay ", ""))
    assert repo() == 1
    out = capsys.readouterr().out
    assert "docs/index.md: the block 'auto:lesson-count' must be there" in out
    assert "README.es.md: a line cannot start with a mark" in out


def test_retired_lessons_stay_in_the_index_and_are_not_counted(repo):
    (repo.root / "learnings/checking/look.md").write_text(LESSON.replace("active", "retired"))
    (repo.root / "CHANGELOG.md").write_text("a new line\n")
    assert repo() == 0
    assert "| retired |" in (repo.root / "learnings/README.md").read_text()
    assert "-->0<" in (repo.root / "README.es.md").read_text()


def install_hooks(folder):
    (folder / "scripts").mkdir()
    shutil.copy(ROOT / "scripts/install_local_ci_hook.sh", folder / "scripts")
    command = ["bash", "scripts/install_local_ci_hook.sh"]
    return subprocess.run(command, cwd=folder, capture_output=True, text=True, check=False)


def test_the_hook_stops_a_commit_with_old_documents(repo):
    assert install_hooks(repo.root).returncode == 0
    shutil.copy(ROOT / "scripts/sync_docs.py", repo.root / "scripts")
    lesson = LESSON.replace("Look first", "Other")
    (repo.root / "learnings/checking/other.md").write_text(lesson)
    (repo.root / "CHANGELOG.md").write_text("a new line\n")
    agents = repo.root / "AGENTS.md"
    agents.write_text(agents.read_text().replace("`docs`,", "`docs`, `scripts`,"))
    who = ["-c", "user.name=t", "-c", "user.email=t@example.com"]

    def commit():
        subprocess.run(["git", "add", "."], cwd=repo.root, check=True)
        command = ["git", *who, "commit", "-qm", "x"]
        return subprocess.run(command, cwd=repo.root, capture_output=True, text=True, check=False)

    first = commit()
    assert first.returncode == 1
    assert "Add them and commit again" in first.stderr
    assert commit().returncode == 0


def test_the_installer_says_when_git_ignores_its_hooks(repo):
    subprocess.run(["git", "config", "core.hooksPath", "other"], cwd=repo.root, check=True)
    done = install_hooks(repo.root)
    assert done.returncode == 1
    assert "Nothing installed" in done.stderr
    assert not (repo.root / ".git/hooks/pre-push").exists()

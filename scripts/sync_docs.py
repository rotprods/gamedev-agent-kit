#!/usr/bin/env python3
"""Keep the indexes and numbers in the documents equal to what is in the repository.

Reads the lessons in learnings/, the skills and the tool registry, and writes only between these marks:
  <!-- auto:name -->...<!-- /auto:name -->
It also finds what a person has to write: a row for a new skill or folder, and a line in the changelog.

Usage:
  python3 scripts/sync_docs.py           # write the blocks, exit 1 if a person has to write something
  python3 scripts/sync_docs.py --check   # write nothing, exit 1 if something is out of date
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("title", "programs", "evidence", "date", "status")
EVIDENCE = ("measured", "observed", "cited")
STATUS = ("active", "retired")
SECTIONS = ("What happened", "Why", "How to avoid it", "How to notice it")
LATEST = 5
# A change here needs a line in CHANGELOG.md
CONTENT = ("learnings/", ".claude/skills/", "plugins/", "templates/", "docs/guides/")

# file -> blocks that it must hold
TARGETS = {
    "README.md": ("skill-count", "tool-count", "lesson-count", "latest-lessons"),
    "README.es.md": ("lesson-count",),
    "docs/index.md": ("lesson-count", "guides"),
    "docs/guides/README.md": ("guides-list",),
    "mkdocs.yml": ("guides-menu",),
    "learnings/README.md": ("lesson-count", "lessons", "programs"),
}


def read_lessons() -> tuple[list[dict], list[str]]:
    lessons, problems = [], []
    for path in sorted((ROOT / "learnings").glob("*/*.md")):
        name = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        head = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
        if not head:
            problems.append(f"{name}: no header. Copy learnings/TEMPLATE.md")
            continue
        data = {}
        for line in head[1].splitlines():
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip()
        wrong = [f"'{f}' is empty or missing" for f in FIELDS if not data.get(f)]
        wrong += [f"unknown field '{k}'" for k in data if k not in FIELDS]
        if not wrong:
            if data["evidence"] not in EVIDENCE:
                wrong.append(f"evidence must be one of {', '.join(EVIDENCE)}")
            if data["status"] not in STATUS:
                wrong.append(f"status must be one of {', '.join(STATUS)}")
            try:
                datetime.date.fromisoformat(data["date"])
            except ValueError:
                wrong.append("date must look like 2026-12-29")
            if "|" in data["title"] + data["programs"]:
                wrong.append("title and programs cannot hold '|'")
            if f"\n# {data['title']}\n" not in text:
                wrong.append("the heading and the title are different")
            wrong += [f"no section '{s}'" for s in SECTIONS if f"\n## {s}\n" not in text]
            if data["evidence"] == "cited" and "https://" not in text:
                wrong.append("evidence is 'cited' and there is no link")
        problems += [f"{name}: {w}" for w in wrong]
        if not wrong:
            data["path"] = path.relative_to(ROOT / "learnings").as_posix()
            data["topic"] = path.parent.name
            lessons.append(data)
    return lessons, problems


def guides() -> list[tuple[str, str]]:
    """File name and heading of each guide, in the order of the headings."""
    out = []
    for path in (ROOT / "docs/guides").glob("*.md"):
        if path.name != "README.md":
            heading = re.search(r"^# (.+)$", path.read_text(encoding="utf-8"), flags=re.M)
            out.append((path.name, heading[1] if heading else path.stem))
    return sorted(out, key=lambda x: x[1].lower())


def skills() -> list[str]:
    return sorted(p.parent.name for p in (ROOT / ".claude/skills").glob("*/SKILL.md"))


def blocks(lessons: list[dict]) -> dict[str, str]:
    active = [x for x in lessons if x["status"] == "active"]
    out = {"lesson-count": str(len(active)), "skill-count": str(len(skills()))}
    registry = json.loads((ROOT / "docs/tool_registry.json").read_text(encoding="utf-8"))
    out["tool-count"] = str(sum(len(m["tools"]) for m in registry["mcps"].values()))

    newest = sorted(active, key=lambda x: x["path"])
    newest.sort(key=lambda x: x["date"], reverse=True)
    rows = [f"- [{x['title']}](learnings/{x['path']})" for x in newest[:LATEST]]
    out["latest-lessons"] = "\n" + "\n".join(rows) + "\n"

    text = []
    for topic in sorted({x["topic"] for x in lessons}):
        text += ["", f"### {topic.replace('-', ' ').capitalize()}", ""]
        text += ["| Lesson | Programs | Evidence |", "|---|---|---|"]
        for x in (x for x in lessons if x["topic"] == topic):
            evidence = x["evidence"] if x["status"] == "active" else "retired"
            text.append(f"| [{x['title']}]({x['path']}) | {x['programs']} | {evidence} |")
    out["lessons"] = "\n".join(text) + "\n\n"

    by_program: dict[str, list[dict]] = {}
    for x in active:
        for program in x["programs"].split(","):
            # "Blender 5.3" and "C++20" -> "Blender" and "C++"
            by_program.setdefault(re.sub(r"\s*\d[\d.]*$", "", program.strip()), []).append(x)
    text = [""]
    for program in sorted(by_program, key=str.lower):
        links = ", ".join(f"[{Path(x['path']).stem}]({x['path']})" for x in by_program[program])
        text.append(f"- **{program}:** {links}")
    out["programs"] = "\n".join(text) + "\n"

    pages = guides()
    out["guides-list"] = "\n" + "".join(f"- [{title}]({name})\n" for name, title in pages)
    out["guides"] = "\n" + "".join(f"- [{title}](guides/{name})\n" for name, title in pages)
    # In the menu the marks are inside YAML comments, so the last line ends with the start of one.
    menu = [f"      - {json.dumps(t, ensure_ascii=False)}: guides/{n}\n" for n, t in pages]
    out["guides-menu"] = "\n" + "".join(menu) + "      # "
    return out


def fill(text: str, name: str, value: str) -> str | None:
    """The text with a block replaced, or None if the block is not there exactly once."""
    start, end = f"<!-- auto:{name} -->", f"<!-- /auto:{name} -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start):
        return None
    before, rest = text.split(start)
    return before + start + value + end + rest.split(end)[1]


def written_by_hand() -> list[str]:
    """Things that only a person can write."""
    problems = []
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    listed = set(re.findall(r"^\| \[([a-z0-9-]+)\]\([^)]*SKILL\.md\)", readme, flags=re.M))
    for name in sorted(set(skills()) ^ listed):
        what = "has no row" if name not in listed else "has a row and does not exist"
        problems.append(f"README.md: the skill '{name}' {what} in the table of skills")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    table = agents.partition("## What is where")[2].partition("\n## ")[0]
    named = set(re.findall(r"`([^`]+)`", "".join(re.findall(r"^\|([^|]+)\|", table, flags=re.M))))
    for name in sorted({f.split("/")[0] for f in tracked() if "/" in f}):
        if not name.startswith(".") and name not in named:
            problems.append(f"AGENTS.md: the folder '{name}' has no row in 'What is where'")
    return problems


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    return done.stdout if done.returncode == 0 else ""


def tracked() -> list[str]:
    return git("ls-files", "--cached", "--others", "--exclude-standard").splitlines()


def changelog_problem(changed: set[str]) -> list[str]:
    content = sorted(f for f in changed if f.startswith(CONTENT))
    if not content or "CHANGELOG.md" in changed:
        return []
    return [f"CHANGELOG.md: add a line. This branch changes {content[0]}"]


def changed_files() -> set[str]:
    """Files that differ from the main branch, with those that are not committed yet."""
    base = git("merge-base", "HEAD", "origin/main").strip()
    if not base:
        print("note: there is no origin/main, so the changelog is not checked")
        return set()
    new = git("ls-files", "--others", "--exclude-standard")
    return set((git("diff", "--name-only", base) + new).splitlines())


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing")
    args = parser.parse_args()
    lessons, problems = read_lessons()
    values = blocks(lessons)
    for name, wanted in TARGETS.items():
        path = ROOT / name
        old = new = path.read_text(encoding="utf-8")
        for block in wanted:
            filled = fill(new, block, values[block])
            if filled is None:
                problems.append(f"{name}: the block 'auto:{block}' must be there exactly once")
            else:
                new = filled
        # Markdown reads a line that starts with a comment as HTML, and shows its links as plain text.
        if re.search(r"^ {0,3}<!-- auto:[a-z-]+ -->\S", new, flags=re.M):
            problems.append(f"{name}: a line cannot start with a mark that has text after it")
        if new != old and args.check:
            problems.append(f"{name}: out of date. Run python3 scripts/sync_docs.py")
        elif new != old:
            path.write_text(new, encoding="utf-8")
            print(f"updated {name}")
    problems += written_by_hand() + changelog_problem(changed_files())
    for problem in problems:
        print(f"FAIL {problem}")
    print(f"{len(lessons)} lessons, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Join a branch with the main one in a temporary folder and run the tests there. Merges nothing.

    check_branch.py --test "bash scripts/ci_local.sh"
    check_branch.py --test "pytest -q" --base origin/main --head my-branch --other origin/another

It fails when the branch changes nothing, clashes with the base, has the marks of an unsolved clash
or a new file over --limit, or when the tests fail on the joined result. It warns of clashes with
each --other branch, which would come after the merge. At the end it prints a seal with the commit:
if the branch moves, the seal is no longer valid.

Fetch before you run it. Needs git 2.38. The test command runs in a shell: use your own. The folder
is new, without submodules or ignored files: put what they need at the start of the test command.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

MARKS = re.compile(r"^(<{7} |>{7} |\|{7} )", re.M)
WHO = ("-c", "user.name=check", "-c", "user.email=check@example.com", "-c", "commit.gpgsign=false")


def git(root, *args, check=True) -> subprocess.CompletedProcess:
    done = subprocess.run(
        ["git", "-C", str(root), "-c", "core.quotepath=off", *args],
        capture_output=True,
        text=True,
        errors="replace",
    )
    if check and done.returncode:
        raise SystemExit(f"git {args[0]}: {done.stderr.strip()}")
    return done


def join(root, a, b) -> tuple[str, list[str]]:
    """Tree that comes from joining a and b, and the files that clash."""
    done = git(
        root, "merge-tree", "--write-tree", "--name-only", "--no-messages", a, b, check=False
    )
    rows = done.stdout.strip().split("\n")
    # an unknown branch also gives 1, the code of a clash, but no tree
    if done.returncode > 1 or not re.fullmatch(r"[0-9a-f]{40,64}", rows[0]):
        raise SystemExit(f"merge-tree: {done.stderr.strip()}")
    return rows[0], rows[1:] if done.returncode else []


def check(root, base, head, test, others=(), limit=2_000_000) -> tuple[list[str], list[str]]:
    errors, notes = [], []
    start = git(root, "merge-base", base, head).stdout.strip()
    rows = git(root, "diff", "--name-status", "--no-renames", "-z", start, head).stdout.split("\0")
    changes = list(zip(rows[::2], rows[1::2], strict=False))
    if not changes:
        return ["the branch changes nothing"], notes
    for kind, name in changes:
        if kind == "D":
            continue
        entry = git(root, "ls-tree", head, "--", name).stdout.split()
        if len(entry) < 3 or entry[1] != "blob":
            continue  # a submodule
        size = int(git(root, "cat-file", "-s", entry[2]).stdout)
        if size > limit:
            if kind == "A":
                errors.append(f"{name}: {size / 1e6:.1f} MB")
        elif MARKS.search(git(root, "cat-file", "blob", entry[2]).stdout):
            errors.append(f"{name}: marks of a clash that nobody solved")
    if gone := [name for kind, name in changes if kind == "D"]:
        notes.append(f"deletes {len(gone)} files: {', '.join(gone[:5])}")
    tree, clash = join(root, base, head)
    if clash:
        return [*errors, f"clashes with {base}: {', '.join(clash)}"], notes
    for other in others:
        if both := join(root, head, other)[1]:
            notes.append(f"clashes with {other}: {', '.join(both[:6])}")
    made = git(
        root, *WHO, "commit-tree", tree, "-p", base, "-p", head, "-m", "trial"
    ).stdout.strip()
    with tempfile.TemporaryDirectory(prefix="check_branch_") as folder:
        place = Path(folder) / "joined"
        git(root, "worktree", "add", "-q", "--detach", str(place), made)
        try:
            done = subprocess.run(
                test, shell=True, cwd=place, capture_output=True, text=True, errors="replace"
            )
        finally:
            git(root, "worktree", "remove", "--force", str(place), check=False)
    if done.returncode:
        tail = "\n    ".join((done.stdout + done.stderr).strip().split("\n")[-15:])
        errors.append(f"the tests fail once joined with {base}:\n    {tail}")
    return errors, notes


def main(argv) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--test", required=True)
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--other", action="append", default=[])
    parser.add_argument("--limit", type=int, default=2_000_000, help="bytes of a new file")
    args = parser.parse_args(argv)
    root = git(".", "rev-parse", "--show-toplevel").stdout.strip()
    head = git(root, "rev-parse", args.head).stdout.strip()
    base = git(root, "rev-parse", args.base).stdout.strip()
    errors, notes = check(root, args.base, head, args.test, args.other, args.limit)
    if args.head == "HEAD" and git(root, "status", "--porcelain").stdout.strip():
        errors.append("there are changes without a commit: they were not tested")
    for text in notes:
        print("note  ", text)
    for text in errors:
        print("ERROR ", text)
    print(f"CLOSED - {len(errors)} errors" if errors else f"OPEN\nSEAL {head} on base {base}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

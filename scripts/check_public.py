#!/usr/bin/env python3
"""Fail when a tracked file holds something that should not be published.

Looks for home folders, private keys, common token formats, links to files that open without a
password, .env files, symlinks that leave the repository and large files outside Git LFS. To look for your own words as well (client names,
project names), put one per line in .private-words, which git ignores.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 5 * 1024 * 1024

PATTERNS = {
    "home folder": rb"/Users/(?!<|\$|you\b|me\b)[A-Za-z0-9._-]+|/home/(?!user\b|runner\b)[a-z][a-z0-9._-]+/"
    rb"|C:\\Users\\(?!<)[A-Za-z0-9._-]+",
    "private key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "token": rb"\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9_-]{32,}"
    rb"|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{20,}|AIza[A-Za-z0-9_-]{35})\b",
    # Generated files of web services: anybody with the link can download them.
    "open file link": rb"https?://[a-z0-9]+\.cloudfront\.net/|[?&]X-Amz-Signature=|\buser_[A-Za-z0-9]{24,}\b",
}


def tracked() -> list[str]:
    command = ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    out = subprocess.run(command, cwd=ROOT, check=True, capture_output=True).stdout
    return [os.fsdecode(name) for name in out.split(b"\0") if name]


def main() -> int:
    patterns = {label: re.compile(rx) for label, rx in PATTERNS.items()}
    words = ROOT / ".private-words"
    if words.is_file():
        found = [re.escape(w.strip().encode()) for w in words.read_text().splitlines() if w.strip()]
        if found:
            patterns["private word"] = re.compile(b"|".join(found), re.IGNORECASE)
    problems, count = [], 0
    for name in tracked():
        path = ROOT / name
        if path.is_symlink():
            target = (path.parent / os.readlink(path)).resolve()
            if ROOT not in target.parents:
                problems.append(f"{name}: symlink leaves the repository")
            continue
        if not path.is_file():  # submodules and files deleted from disk
            continue
        count += 1
        data = path.read_bytes()
        if re.fullmatch(r"\.env(\..+)?", path.name) and not path.name.endswith("example"):
            problems.append(f"{name}: environment file")
        if len(data) > MAX_BYTES:
            problems.append(f"{name}: {len(data) // 1024 // 1024} MB, use Git LFS")
        for label, pattern in patterns.items():
            for text, where in ((data, ""), (os.fsencode(name), " (file name)")):
                match = pattern.search(text)
                if match:
                    line = text[: match.start()].count(b"\n") + 1
                    # never print the match itself: it may be a secret
                    problems.append(f"{name}:{line}: {label}{where}")
    for problem in problems:
        print(f"FAIL {problem}")
    print(f"{count} files checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

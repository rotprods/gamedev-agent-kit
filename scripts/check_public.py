#!/usr/bin/env python3
"""Fail when something that should not be published is in a file, or in a commit that is about to be pushed.

Usage: python3 scripts/check_public.py                     the files, and the commits that are not on `origin`
       python3 scripts/check_public.py --pre-push REMOTE   what `git push` sends, as the pre-push hook receives it

A commit counts with everything that becomes public with it: author, committer, message, and each file that it
adds, even if a later commit deletes the file.

Your own words (names of clients, projects and people) never go in this repository. Put them, one per line, in
~/.config/gamedev-agent-kit/private-words.txt, or in the file that KIT_PRIVATE_WORDS_FILE names, or in
KIT_PRIVATE_WORDS with commas between them. Without a list the check warns and goes on.
"""

from __future__ import annotations

import os
import re
import struct
import subprocess
import sys
import unicodedata
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 5 * 1024 * 1024

PATTERNS = {
    "home folder": rb"/Users/(?!<|\$|you\b|me\b)[A-Za-z0-9._-]+"
    rb"|(?<![\w./-])/home/(?!user\b|runner\b|you\b|me\b)[a-z][a-z0-9._-]+"
    rb"|C:\\{1,2}Users\\{1,2}(?!<)[A-Za-z0-9._-]+|-Users-(?!you\b)[A-Za-z0-9]+-",
    "private key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "token": rb"\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9_-]{32,}"
    rb"|(?:AKIA|ASIA)[0-9A-Z]{16}|xox[abeprs]-[A-Za-z0-9-]{20,}|AIza[A-Za-z0-9_-]{35}|npm_[A-Za-z0-9]{36}"
    rb"|hf_[A-Za-z0-9]{30,}|glpat-[A-Za-z0-9_-]{20,}|[sr]k_live_[A-Za-z0-9]{20,}|GOCSPX-[A-Za-z0-9_-]{28}"
    rb"|ya29\.[A-Za-z0-9_-]{30,}|pypi-[A-Za-z0-9_-]{50,}|ntn_[A-Za-z0-9]{40,}"
    rb"|eyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,})"
    rb"|hooks\.slack\.com/services/\w+/\w+/\w+"
    # A name such as api_key, then a long value in quotes that holds letters and digits.
    rb"|(?i:api_?key|secret|token|passw(?:or)?d)[\"']?\s*[:=]\s*[\"'](?=[^\"'\s]*\d)(?=[^\"'\s]*[A-Za-z])"
    rb"[A-Za-z0-9+/=_-]{20,}[\"']",
    # Generated files of web services: anybody with the link can download them.
    "open file link": rb"https?://[a-z0-9]+\.cloudfront\.net/|[?&]X-Amz-Signature=|\buser_[A-Za-z0-9]{24,}\b",
    "private storage link": rb"\b(?:drive|docs)\.google\.com/[^\s\"'<>)]*[A-Za-z0-9_-]{20,}"
    rb"|\bphotos\.(?:app\.goo\.gl|google\.com/share)/\w+|\bdropbox\.com/(?:s|sh|scl)/\w+|\b1drv\.ms/\w+",
    "chat session link": rb"\bclaude\.ai/(?:code/|chat/|share/|project/|public/)[\w/-]*\d[\w-]{3,}"
    rb"|\bsession_[A-Za-z0-9]{20,}|\bchatgpt\.com/(?:c|g|share)/[\w-]{8,}",
    "email address": rb"[A-Za-z0-9._%+-]+(?:\[bot\])?@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b",
}
# Addresses that belong to nobody. `icon@2x.png` is a file and `git@host` is a way to clone.
FINE_EMAIL = re.compile(
    rb"(?:git|no-?reply)@.*|.*@(?:users\.noreply\.github\.com|(?:.+\.)?example\.(?:com|org|net)"
    rb"|.+\.(?:invalid|test|example|png|jpe?g|webp|gif|svg))",
    re.IGNORECASE,
)
XMP_PLACE = rb"GPSLatitude\s*(?:>|=\s*[\"'])\s*[\d+-]"
VIDEO_PLACE = rb"\xa9xyz.{4}[+-]\d|[+-]\d\d\.\d{3,}[+-]\d{3}\.\d{3,}[+-/]"
PLACE = re.compile(XMP_PLACE + b"|" + VIDEO_PLACE, re.DOTALL)
COMPILED = {label: re.compile(rx) for label, rx in PATTERNS.items()}


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def tracked() -> list[str]:
    out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return [os.fsdecode(name) for name in out.split(b"\0") if name]


# ---- your own words


def plain(text: str) -> str:
    """Lower case and without accents, so that a word is found however it was typed."""
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c)).casefold()


def private_words() -> re.Pattern | None:
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    chosen = os.environ.get("KIT_PRIVATE_WORDS_FILE")
    outside = Path(chosen) if chosen else config / "gamedev-agent-kit/private-words.txt"
    lines = os.environ.get("KIT_PRIVATE_WORDS", "").split(",")
    for path in (outside, ROOT / ".private-words"):
        if path.is_file():
            lines += path.read_text(encoding="utf-8").splitlines()
    rules = []
    for line in lines:
        parts = re.findall(r"[^\W_]+", plain(line))
        if not parts or line.lstrip().startswith("#"):
            continue
        rule = r"[\W_]{0,3}".join(parts)
        # A short word is often part of another one, so it has to stand alone.
        rules.append(rule if len("".join(parts)) > 5 else rf"(?<![^\W_]){rule}(?![^\W_])")
    if not rules:
        print(
            f"WARN no list of your own private words, so names are not checked. Write one in {shown(str(outside))}"
        )
        return None
    return re.compile("|".join(rules))


# ---- what is looked for


def has_place(data: bytes) -> bool:
    """Whether an EXIF block in these bytes holds a latitude or a longitude."""
    for start in re.finditer(rb"II\*\0|MM\0\*", data):
        base, order = start.start(), "<" if start.group()[:1] == b"I" else ">"

        def entries(offset: int, base: int = base, order: str = order) -> dict[int, int]:
            count = struct.unpack_from(order + "H", data, base + offset)[0]
            rows = (
                struct.unpack_from(order + "HHII", data, base + offset + 2 + 12 * i)
                for i in range(count)
            )
            return {tag: value for tag, _, _, value in rows}

        try:
            place = entries(entries(struct.unpack_from(order + "I", data, base + 4)[0])[0x8825])
        except (struct.error, KeyError):  # cut short, not EXIF after all, or no place in it
            continue
        if 2 in place or 4 in place:
            return True
    return False


def private_parts(data: bytes, words: re.Pattern | None) -> Iterator[tuple[str, int]]:
    """Each kind of private thing in the data, with the line of the first one."""
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        data = data.decode("utf-16", "replace").encode()
    binary = b"\0" in data
    for label, pattern in COMPILED.items():
        for match in pattern.finditer(data):
            if label == "email address":
                # Pictures and models hold random bytes that look like a very short address.
                if FINE_EMAIL.fullmatch(match.group()) or (binary and len(match.group()) < 12):
                    continue
            yield label, data[: match.start()].count(b"\n") + 1
            break
    if words:
        text = plain(data.decode("utf-8", "replace"))
        match = words.search(text)
        if match:
            yield "private word", text[: match.start()].count("\n") + 1
    if binary and (PLACE.search(data) or has_place(data)):
        yield "GPS position", 0


def shown(name: str) -> str:
    """The name, unless it holds something private itself. What was found is never printed."""
    name = name.replace(str(Path.home()), "~")
    return name if name.isprintable() else ascii(name)


def check_file(name: str, data: bytes, words: re.Pattern | None, where: str = "") -> list[str]:
    in_name = [label for label, _ in private_parts(os.fsencode(name), words)]
    label = f"a file in {Path(name).suffix or 'the repository'}" if in_name else shown(name)
    problems = [f"{label}: {kind} (file name){where}" for kind in in_name]
    base = Path(name).name
    if re.fullmatch(r"\.env(\..+)?", base) and not base.endswith("example"):
        problems.append(f"{label}: environment file{where}")
    if base == ".private-words":
        problems.append(f"{label}: list of private words{where}")
    if len(data) > MAX_BYTES:
        problems.append(f"{label}: {len(data) // 1024 // 1024} MB, use Git LFS{where}")
    for kind, line in private_parts(data, words):
        problems.append(f"{label}{f':{line}' if line else ''}: {kind}{where}")
    return problems


# ---- where it is looked for


def check_tree(words: re.Pattern | None) -> tuple[int, list[str]]:
    problems, count = [], 0
    for name in tracked():
        path = ROOT / name
        if path.is_symlink():
            if ROOT not in (path.parent / os.readlink(path)).resolve().parents:
                problems.append(f"{shown(name)}: symlink leaves the repository")
        elif path.is_file():  # not a submodule, and not deleted from disk
            count += 1
            problems += check_file(name, path.read_bytes(), words)
    return count, problems


def check_commits(tips: list[str], remote: str, words: re.Pattern | None) -> tuple[int, list[str]]:
    """Look at each commit, tag and file that is in the tips and not on the remote."""
    problems, count = [], 0
    listed = git("rev-list", "--objects", *tips, "--not", f"--remotes={remote}") if tips else b""
    for line in listed.splitlines():
        sha, _, name = line.partition(b" ")
        kind = git("cat-file", "-t", sha.decode()).decode().strip()
        if kind == "tree":
            continue
        data = git("cat-file", kind, sha.decode())
        if kind == "blob":
            problems += check_file(os.fsdecode(name), data, words, " (in the commits)")
            continue
        count += kind == "commit"
        for label, _ in private_parts(data, words):
            problems.append(
                f"{kind} {sha.decode()[:9]}: {label} in the author, committer or message"
            )
    return count, problems


def main(argv: list[str] | tuple[str, ...] = ()) -> int:
    words = private_words()
    files, problems = 0, []
    if argv and argv[0] == "--pre-push":
        remote = argv[1]
        rows = [line.split() for line in sys.stdin if line.strip()]
        rows = [row for row in rows if row[1].strip("0")]  # zeros: a branch is deleted
        tips, names = [row[1] for row in rows], [row[2] for row in rows]
    else:
        files, problems = check_tree(words)
        head = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", "HEAD"], cwd=ROOT, capture_output=True
        )
        branch = subprocess.run(
            ["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True
        )
        remote, tips = "origin", ["HEAD"] if head.returncode == 0 else []
        names = [branch.stdout.strip()]
    for name in names:
        problems += [
            f"branch name or tag name: {label}"
            for label, _ in private_parts(os.fsencode(name), words)
        ]
    commits, found = check_commits(tips, remote, words)
    problems += found
    for problem in problems:
        print(f"FAIL {problem}")
    print(f"{files} files and {commits} new commits checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

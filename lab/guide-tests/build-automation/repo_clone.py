#!/usr/bin/env python3
"""Clone size and time with binaries: plain Git, partial clone, shallow clone, Git LFS. Usage: repo_clone.py WORKDIR"""

import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

WORK = Path(sys.argv[1]).resolve()
shutil.rmtree(WORK, ignore_errors=True)
(WORK / "home").mkdir(parents=True)
ENV = dict(
    os.environ,
    HOME=str(WORK / "home"),
    GIT_CONFIG_NOSYSTEM="1",
    GIT_AUTHOR_NAME="a",
    GIT_AUTHOR_EMAIL="a@x",
    GIT_COMMITTER_NAME="a",
    GIT_COMMITTER_EMAIL="a@x",
)
FILES, VERSIONS, SIZE = 8, 10, 2_000_000


def git(cwd, *a, check=True):
    p = subprocess.run(
        ["git", "-C", str(cwd), *a], env=ENV, capture_output=True, text=True, errors="replace"
    )
    if check and p.returncode:
        sys.exit(f"git {a}: {p.stderr}")
    return p


def size(path):
    return sum(f.stat().st_size for f in Path(path).rglob("*") if f.is_file()) / 1e6


def build(name, lfs):
    src, bare = WORK / name, WORK / (name + ".git")
    git(WORK, "init", "-q", "-b", "main", str(src))
    git(WORK, "init", "-q", "--bare", "-b", "main", str(bare))
    git(bare, "config", "uploadpack.allowFilter", "true")
    if lfs:
        git(src, "lfs", "install")
        git(src, "lfs", "track", "*.bin")
    r = random.Random(1)
    for v in range(VERSIONS):
        for i in range(FILES):
            (src / f"a{i}.bin").write_bytes(
                r.randbytes(SIZE)
            )  # incompressible, like textures or audio
        git(src, "add", "-A")
        git(src, "commit", "-qm", f"v{v}")
    git(src, "remote", "add", "origin", bare.as_uri())
    git(src, "push", "-q", "origin", "main")
    return bare


def clone(label, bare, *flags):
    dst = WORK / "c"
    shutil.rmtree(dst, ignore_errors=True)
    t = time.perf_counter()
    git(WORK, "clone", "-q", *flags, bare.as_uri(), str(dst))
    t = time.perf_counter() - t
    tree = sum(f.stat().st_size for f in dst.glob("*.bin")) / 1e6
    print(f"{label:34} .git={size(dst / '.git'):7.1f} MB  tree={tree:5.1f} MB  time={t:5.2f} s")
    return dst


print(git(WORK, "--version").stdout.strip(), "|", git(WORK, "lfs", "version").stdout.strip())
print(
    f"{FILES} files of {SIZE / 1e6:.0f} MB, {VERSIONS} versions each: {FILES * VERSIONS * SIZE / 1e6:.0f} MB of history"
)
git(WORK, "config", "--global", "init.defaultBranch", "main")
plain = build("plain", False)
clone("plain git, full", plain)
clone("plain git, --depth=1", plain, "--depth=1")
part = clone("plain git, --filter=blob:none", plain, "--filter=blob:none")

old = git(part, "rev-parse", "HEAD~5").stdout.strip()
git(part, "checkout", "-q", old)
print(
    f"{'  after checkout of HEAD~5':34} .git={size(part / '.git'):7.1f} MB (old blobs fetched on demand)"
)
plain.rename(WORK / "gone")
for what, args in (
    ("log --oneline", ["log", "--oneline", "main"]),
    ("log --stat", ["log", "--stat", "main"]),
    ("checkout HEAD~9", ["checkout", "-q", "main~9"]),
):
    p = git(part, *args, check=False)
    print(f"  partial clone, server gone: {what:16} exit={p.returncode}")
(WORK / "gone").rename(plain)

lfs = build("lfs", True)
git(WORK, "lfs", "install", "--skip-repo")
c = clone("Git LFS, full", lfs)
ENV["GIT_LFS_SKIP_SMUDGE"] = "1"
c = clone("Git LFS, GIT_LFS_SKIP_SMUDGE=1", lfs)
head = (c / "a0.bin").read_bytes()
print(f"  a skipped file is {len(head)} bytes and starts: {head.splitlines()[0].decode()}")
print(
    f"LFS server side holds {size(lfs / 'lfs'):.0f} MB; plain server side holds {size(plain):.0f} MB"
)

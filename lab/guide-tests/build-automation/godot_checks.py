#!/usr/bin/env python3
"""Exit codes, import cache and pack determinism of a Godot binary. Usage: godot_checks.py GODOT WORKDIR"""

import hashlib
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import time
import zlib
from pathlib import Path

GODOT, WORK = str(Path(sys.argv[1]).resolve()), Path(sys.argv[2]).resolve()
ENV = dict(
    os.environ,
    HOME=str(WORK / "home"),
    XDG_DATA_HOME=str(WORK / "home/data"),
    XDG_CONFIG_HOME=str(WORK / "home/config"),
    XDG_CACHE_HOME=str(WORK / "home/cache"),
)


def png(path, size, seed):
    r = random.Random(seed)
    raw = b"".join(b"\0" + r.randbytes(size * 3) for _ in range(size))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))

    head = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", head)
        + chunk(b"IDAT", zlib.compress(raw, 6))
        + chunk(b"IEND", b"")
    )


def project(path, images=0, files=None):
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
    main = 'run/main_scene="res://main.tscn"\n' if files and "main.tscn" in files else ""
    (path / "project.godot").write_text(
        'config_version=5\n\n[application]\nconfig/name="t"\n' + main
    )
    (path / "export_presets.cfg").write_text(
        '[preset.0]\nname="p"\nplatform="Linux"\nexport_filter="all_resources"\n'
        'runnable=true\ninclude_filter=""\nexclude_filter=""\nexport_path=""\n\n'
        '[preset.0.options]\ncustom_template/debug=""\n'
    )
    for i in range(images):
        png(path / f"img{i:03}.png", 256, i)
    for name, text in (files or {}).items():
        (path / name).write_text(text)
    return path


def run(path, *args, timeout=40):
    t = time.perf_counter()
    try:
        p = subprocess.run(
            [GODOT, "--headless", "--path", str(path), *args],
            env=ENV,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
        )
        code, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as e:
        code, out = (
            "hang",
            (e.stdout or b"").decode(errors="replace") + (e.stderr or b"").decode(errors="replace"),
        )
    errs = len(re.findall(r"^(SCRIPT ERROR|ERROR|Parse Error)", out, re.M))
    return code, errs, time.perf_counter() - t


def scene(script):
    return (
        f'[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://{script}" id="1"]\n\n'
        '[node name="M" type="Node"]\nscript = ExtResource("1")\n'
    )


print(
    "version", subprocess.run([GODOT, "--version"], capture_output=True, text=True).stdout.strip()
)

print("\n## 1. exit code and error lines, by command")
bad = "extends Node\nfunc _ready():\n\tvar x = (\n"
boom = "extends Node\nfunc _ready():\n\tvar n: Node = null\n\tn.queue_free()\n\tprint('after')\n"
good = "extends Node\nfunc _ready():\n\tpass\n"
tool = "extends SceneTree\nfunc _init():\n\tvar n = null\n\tn.foo()\n\tquit(0)\n"
cases = []
for label, src in (("good", good), ("parse error", bad), ("runtime null call", boom)):
    d = project(WORK / "codes", files={"main.gd": src, "main.tscn": scene("main.gd")})
    for name, args in (
        ("--import", ["--import"]),
        ("--check-only", ["--check-only", "--script", "res://main.gd"]),
        ("run scene --quit-after 5", ["--quit-after", "5"]),
        ("--export-pack", ["--export-pack", "p", str(WORK / "codes.pck")]),
        ("run pack --quit-after 5", ["--main-pack", str(WORK / "codes.pck"), "--quit-after", "5"]),
    ):
        code, errs, _ = run(d, *args)
        print(f"{label:18} {name:26} exit={code!s:5} error_lines={errs}")
for label, src in (
    ("parse error", "extends SceneTree\nfunc _init():\n\tvar x = (\n"),
    ("error before quit(0)", tool),
    ("quit(3)", "extends SceneTree\nfunc _init():\n\tquit(3)\n"),
):
    d = project(WORK / "tool", files={"t.gd": src})
    code, errs, _ = run(d, "--script", "res://t.gd", timeout=15)
    print(f"{label:18} {'--script (SceneTree tool)':26} exit={code!s:5} error_lines={errs}")

print("\n## 2. import time, 120 PNG 256x256 noise images (seconds)")
d = project(WORK / "imp", images=120)


def timed(label, path, reps=1, before=None):
    ts = []
    for _ in range(reps):
        if before:
            before()
        code, errs, s = run(path, "--import", timeout=80)
        ts.append(s)
    imported = list((path / ".godot/imported").glob("*.ctex"))
    print(
        f"{label:52} median={sorted(ts)[len(ts) // 2]:.2f} exit={code} errors={errs} ctex={len(imported)}"
    )


def stamps(path):
    return {p.name: p.stat().st_mtime_ns for p in (path / ".godot/imported").glob("*.ctex")}


timed("empty project, nothing to import", project(WORK / "empty"), 3)
timed("cold (no .godot)", d, 3, lambda: shutil.rmtree(d / ".godot", ignore_errors=True))
timed("warm (nothing changed)", d, 3)


def rewritten(label, path, action):
    old = stamps(path)
    action()
    timed(label, path)
    new = stamps(path)
    print(f"{'':4}ctex files rewritten: {sum(old.get(k) != v for k, v in new.items())}")


rewritten(
    "all sources touched (new mtime, same bytes)", d, lambda: [os.utime(p) for p in d.glob("*.png")]
)
rewritten("one image changed", d, lambda: png(d / "img000.png", 256, 999))
copy = WORK / "imp_other_path"
shutil.rmtree(copy, ignore_errors=True)
shutil.copytree(d, copy, copy_function=shutil.copyfile)
rewritten("cache restored at another path, new mtimes", copy, lambda: None)
print(
    f"size: sources={sum(p.stat().st_size for p in d.glob('*.png'))} B, "
    f".godot={sum(p.stat().st_size for p in (d / '.godot').rglob('*') if p.is_file())} B"
)

print("\n## 3. is --export-pack reproducible?")


def pack(path, name):
    out = WORK / name
    out.unlink(missing_ok=True)
    code, errs, _ = run(path, "--export-pack", "p", str(out), timeout=80)
    return hashlib.sha256(out.read_bytes()).hexdigest()[:16], out.stat().st_size, code


print("same tree, twice:      ", pack(d, "a.pck"), pack(d, "b.pck"))
shutil.rmtree(d / ".godot")
print("after deleting .godot: ", pack(d, "c.pck"))
shutil.rmtree(copy / ".godot")
shutil.copyfile(d / "img000.png", copy / "img000.png")
print("same sources, other dir, no cache:", pack(copy, "d.pck"))

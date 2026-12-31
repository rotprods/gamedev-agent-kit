#!/usr/bin/env python3
"""Where Godot's exit code and log miss a broken script, or blame a good one. Usage: godot_blindspots.py GODOT WORKDIR"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

GODOT, WORK = str(Path(sys.argv[1]).resolve()), Path(sys.argv[2]).resolve()
ENV = dict(
    os.environ,
    HOME=str(WORK / "home"),
    XDG_DATA_HOME=str(WORK / "home/data"),
    XDG_CONFIG_HOME=str(WORK / "home/config"),
    XDG_CACHE_HOME=str(WORK / "home/cache"),
)
GOOD = "extends Node\nfunc _ready():\n\tpass\n"
BAD = "extends Node\nfunc _ready():\n\tvar x = (\n"
SCENE = (
    '[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://main.gd" id="1"]\n\n'
    '[node name="M" type="Node"]\nscript = ExtResource("1")\n'
)
PRESET = (
    '[preset.0]\nname="p"\nplatform="Linux"\nexport_filter="all_resources"\nrunnable=true\ninclude_filter=""\n'
    'exclude_filter=""\nexport_path=""\n\n[preset.0.options]\ncustom_template/debug=""\n'
)


def project(name, files, extra=""):
    path = WORK / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
    (path / "project.godot").write_text(
        'config_version=5\n\n[application]\nconfig/name="t"\n'
        'run/main_scene="res://main.tscn"\n' + extra
    )
    for f, text in {
        "export_presets.cfg": PRESET,
        "main.tscn": SCENE,
        "main.gd": GOOD,
        **files,
    }.items():
        (path / f).write_text(text)
    return path


def run(label, path, *args):
    p = subprocess.run(
        [GODOT, "--headless", "--path", str(path), *args],
        env=ENV,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=60,
    )
    errs = len(re.findall(r"^(SCRIPT ERROR|ERROR|Parse Error)", p.stdout + p.stderr, re.M))
    print(f"{label:52} exit={p.returncode} error_lines={errs}")


def pack(label, path, name):
    out = WORK / name
    out.unlink(missing_ok=True)
    run(label, path, "--export-pack", "p", str(out))
    print(f"{'':4}pack written: {out.exists()}")


print("## a parse error in a script that nothing loads")
d = project("unused", {"loose.gd": BAD})
run("--import", d, "--import")
pack("--export-pack", d, "a.pck")
print("\n## a parse error in the main script, output file deleted first")
pack("--export-pack", project("used", {"main.gd": BAD}), "b.pck")
print("\n## release export on a machine without export templates")
run(
    "--export-release, good project",
    project("rel", {}),
    "--export-release",
    "p",
    str(WORK / "rel.x86_64"),
)
print("\n## --check-only on GOOD scripts")
d = project(
    "auto",
    {"g.gd": "extends Node\nvar v = 1\n", "u.gd": "extends Node\nfunc _ready():\n\tprint(G.v)\n"},
    '\n[autoload]\nG="*res://g.gd"\n',
)
run("--import (project with an autoload G)", d, "--import")
run("--check-only, script that uses the autoload", d, "--check-only", "--script", "res://u.gd")
d = project("cls", {"k.gd": "class_name K\nextends Node\n", "u.gd": "extends Node\nvar k: K\n"})
run("--check-only, uses a class_name, before --import", d, "--check-only", "--script", "res://u.gd")
run("--import", d, "--import")
run("--check-only, the same, after --import", d, "--check-only", "--script", "res://u.gd")

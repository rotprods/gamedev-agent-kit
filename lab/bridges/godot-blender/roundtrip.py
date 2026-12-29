#!/usr/bin/env python3
"""Copy a .glb into a Godot 4 project and write a scene that shows it.

Usage:
  python3 lab/bridges/godot-blender/roundtrip.py --glb SM_Crate_01.glb --project path/to/project
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

# ruff: noqa: E501
SCENE = """[gd_scene load_steps=2 format=3]

[ext_resource type="PackedScene" path="res://assets/props/{name}.glb" id="1_model"]

[node name="{name}" type="Node3D"]

[node name="Model" parent="." instance=ExtResource("1_model")]

[node name="Camera3D" type="Camera3D" parent="."]
transform = Transform3D(0.707107, -0.353553, 0.612372, 0, 0.866025, 0.5, -0.707107, -0.353553, 0.612372, 3, 2.5, 3)
current = true

[node name="Sun" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.707107, -0.5, 0.5, 0, 0.707107, 0.707107, -0.707107, -0.5, 0.5, 0, 5, 0)
"""


def place(glb: Path, project: Path, force: bool = False) -> dict:
    """Return the files written. Raises ValueError when something is wrong with the input."""
    if not (project / "project.godot").is_file():
        raise ValueError(f"{project} is not a Godot project (no project.godot)")
    if not glb.is_file() or glb.read_bytes()[:4] != b"glTF":
        raise ValueError(f"{glb} is not a .glb file")
    name = glb.stem
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError(f"rename {glb.name}: use only letters, numbers, _ and -")
    model = project / "assets" / "props" / f"{name}.glb"
    scene = project / "scenes" / f"{name}.tscn"
    if scene.exists() and not force:
        raise ValueError(f"{scene} exists, pass --force to replace it")
    model.parent.mkdir(parents=True, exist_ok=True)
    scene.parent.mkdir(parents=True, exist_ok=True)
    if model.resolve() != glb.resolve():
        shutil.copyfile(glb, model)
    scene.write_text(SCENE.format(name=name), encoding="utf-8")
    return {"model": str(model), "scene": str(scene), "bytes": model.stat().st_size}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--glb", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True, help="folder with project.godot")
    parser.add_argument("--force", action="store_true", help="replace an existing scene")
    args = parser.parse_args()
    try:
        print(json.dumps(place(args.glb, args.project, args.force), indent=2))
    except ValueError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

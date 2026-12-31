"""Check that the parts of a Blender model touch what they should and that nothing floats.

    blender -b --factory-startup --python-exit-code 2 -P check_gaps.py -- parts.json model.blend
    blender -b --factory-startup --python-exit-code 2 -P check_gaps.py -- --selftest

parts.json has one of two forms. {"part name": {"on": "other part", or a list, or null}}, or the
list of check_parts.py: {"parts": [{"name": ..., "parent": ..., "no_touch": ...}]}, where the parent
is the support. The part name is the object name in Blender. Other keys are ignored. The floor is
Z = 0.

It compares world bounding boxes, not surfaces: a round or L-shaped part can pass and still show a
gap. Exit code 0 = no problems, 1 = problems found, 2 = it could not run.
"""

import json
import sys

import bpy

TOLERANCE_MM = 0.05


def supports_by_name(data):
    """Turn both forms of parts.json into {name: {"on": support, "apart": bool}}."""
    if not isinstance(data.get("parts"), list):
        return data
    return {
        part["name"]: {"on": part.get("parent"), "apart": bool(part.get("no_touch"))}
        for part in data["parts"]
    }


def world_box(obj, depsgraph):
    """Corners of the evaluated mesh in mm, and its triangle count. None if it has no mesh."""
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh() if obj.type == "MESH" else None
    if mesh is None or not mesh.vertices:
        return None
    scale = bpy.context.scene.unit_settings.scale_length * 1000
    points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    low = [min(p[axis] for p in points) * scale for axis in range(3)]
    high = [max(p[axis] for p in points) * scale for axis in range(3)]
    mesh.calc_loop_triangles()
    triangles = len(mesh.loop_triangles)
    evaluated.to_mesh_clear()
    return low, high, triangles


def distance(a, b):
    """Largest gap on any axis. Zero or less: the boxes touch or overlap."""
    return max(max(a[0][axis] - b[1][axis], b[0][axis] - a[1][axis]) for axis in range(3))


def inspect(parts):
    """Return the list of problems and the total of triangles."""
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    problems, boxes = [], {}
    for name in parts:
        obj = bpy.data.objects.get(name)
        box = world_box(obj, depsgraph) if obj else None
        if box is None:
            problems.append(f"MISSING {name}: no mesh object with that name")
        else:
            boxes[name] = box

    neighbours = {name: set() for name in boxes}
    for name, part in parts.items():
        supports = part.get("on") or []
        for support in [supports] if isinstance(supports, str) else supports:
            if support not in parts or support == name:
                problems.append(f"BAD_SUPPORT {name}: {support}")
            elif name in boxes and support in boxes:
                gap = distance(boxes[name], boxes[support])
                if gap > TOLERANCE_MM and not part.get("apart"):
                    problems.append(f"GAP {name} to {support}: {gap:.2f} mm")
                else:
                    neighbours[name].add(support)
                    neighbours[support].add(name)

    for name, (low, _, _) in boxes.items():
        if low[2] < -TOLERANCE_MM:
            problems.append(f"BELOW_FLOOR {name}: {low[2]:.2f} mm")

    # A part is held only if a chain of contacts takes it to the floor. Without this, two parts that
    # hold each other up in the air would pass.
    held = {name for name, (low, _, _) in boxes.items() if low[2] <= TOLERANCE_MM}
    pending = list(held)
    while pending:
        new = neighbours[pending.pop()] - held
        held |= new
        pending.extend(new)
    problems += [f"FLOATING {name}" for name in boxes if name not in held]
    return problems, sum(box[2] for box in boxes.values())


def hanging(listed):
    """The same list, where the last part says why it does not touch."""
    *rest, last = listed["parts"]
    return {"parts": [*rest, {**last, "no_touch": "it hangs from a cable"}]}


def selftest():
    """Build a small table, then break it on purpose. Every fault must be found."""
    # name: (size in mm, centre in mm, on)
    table = {
        "leg_l": ((40, 400, 700), (-300, 0, 350), None),
        "leg_r": ((40, 400, 700), (300, 0, 350), None),
        "top": ((800, 500, 30), (0, 0, 715), ["leg_l", "leg_r"]),
        "lamp": ((100, 100, 300), (0, 0, 880), "top"),
    }

    def moved(name, dz):
        size, at, on = table[name]
        return {**table, name: (size, (at[0], at[1], at[2] + dz), on)}

    def without_object(name):
        return {**table, name: (None, None, table[name][2])}

    flying = {"a": ((50, 50, 50), (0, 900, 900), "b"), "b": ((50, 50, 50), (0, 900, 950), "a")}
    cases = [
        ("correct table", table, None),
        ("lamp 5 mm too high", moved("lamp", 5), "GAP lamp"),
        ("leg under the floor", moved("leg_l", -5), "BELOW_FLOOR leg_l"),
        (
            "support that does not exist",
            {**table, "lamp": (*table["lamp"][:2], "shelf")},
            "BAD_SUPPORT",
        ),
        ("object missing in Blender", without_object("lamp"), "MISSING lamp"),
        ("two parts that hold each other in the air", {**table, **flying}, "FLOATING a"),
    ]
    listed = {
        "parts": [
            {"name": "leg_l", "parent": None},
            {"name": "leg_r", "parent": None},
            {"name": "top", "parent": "leg_l"},
            {"name": "lamp", "parent": "top"},
        ]
    }
    cases += [
        ("the same table as a list", table, None, listed),
        ("list, lamp too high", moved("lamp", 5), "GAP lamp", listed),
        ("list, lamp hangs on purpose", moved("lamp", 5), None, hanging(listed)),
    ]
    passed = 0
    for title, model, expected, *written in cases:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for name, (size, at, _) in model.items():
            if size is None:
                continue
            bpy.ops.mesh.primitive_cube_add(size=1, location=[v / 1000 for v in at])
            bpy.context.object.name = name
            bpy.context.object.scale = [v / 1000 for v in size]
        data = written[0] if written else {name: {"on": on} for name, (_, _, on) in model.items()}
        problems, _ = inspect(supports_by_name(data))
        ok = any(p.startswith(expected) for p in problems) if expected else not problems
        passed += ok
        print("OK  " if ok else "FAIL", title, "->", problems or "no problems")
    print(f"SELFTEST {passed}/{len(cases)}")
    return passed == len(cases)


def main():
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    if args == ["--selftest"]:
        return 0 if selftest() else 1
    if len(args) != 2:
        print(__doc__)
        return 2
    with open(args[0], encoding="utf-8") as file:
        parts = supports_by_name(json.load(file))
    bpy.ops.wm.open_mainfile(filepath=args[1], use_scripts=False)
    problems, triangles = inspect(parts)
    print(*problems, sep="\n")
    print(f"PARTS {len(parts)} PROBLEMS {len(problems)} TRIANGLES {triangles}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

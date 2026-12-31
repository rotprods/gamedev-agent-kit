#!/usr/bin/env python3
"""Check a parts.json before anything is built. Standard library only.

    python3 check_parts.py parts.json

Exit code 0: no fault. 1: faults, one per line. 2: the file cannot be read.
It reads numbers only. Contact is tested on boxes aligned with the axes, not on meshes.
The unit is mm, cm or m. Parts may be 1 mm apart, or max_gap, which is in the unit of the file.
"""

import json
import math
import re
import sys

TOP = {"object", "unit", "frame", "parts"}
PART = {
    "name",
    "parent",
    "size",
    "at",
    "from",
    "critical",
    "unseen",
    "hinge",
    "slide",
    "max_gap",
    "no_touch",
}
HINGE = {"point", "axis", "limits_deg", "from", "off_body"}
SLIDE = {"axis", "limits", "from"}
FROM = {"observed", "inferred", "unknown"}
NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
DEFAULT_GAP = {"mm": 1.0, "cm": 0.1, "m": 0.001}  # always one millimetre
LARGEST = 1e12  # above this, the squares of the distances overflow


def _no_duplicate_keys(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError(f"key written twice: {key!r}")
        seen[key] = value
    return seen


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return abs(value) <= LARGEST  # false for NaN and infinity too
    except OverflowError:
        return False


def triple(value):
    return isinstance(value, list) and len(value) == 3 and all(map(number, value))


def text(value):
    return isinstance(value, str) and bool(value.strip())


def box(part):
    return [(c - s / 2, c + s / 2) for c, s in zip(part["at"], part["size"])]


def gap(a, b):
    """Distance between two boxes. 0 when they touch or overlap."""
    return math.sqrt(sum(max(0.0, a[i][0] - b[i][1], b[i][0] - a[i][1]) ** 2 for i in range(3)))


def point_gap(point, b):
    return gap([(v, v) for v in point], b)


def unit_axis(axis):
    return triple(axis) and abs(math.hypot(*axis) - 1.0) <= 1e-6


def ordered(limits):
    return (
        isinstance(limits, list)
        and len(limits) == 2
        and all(map(number, limits))
        and limits[0] < limits[1]
    )


def check(data):
    faults = []

    def fault(code, where, message):
        faults.append(f"{code} {where}: {message}")

    if not isinstance(data, dict):
        return ["SHAPE file: the top level must be an object"]
    for key in sorted(set(data) - TOP):
        fault("FIELD", "file", f"unknown field {key!r}")
    for key in ("object", "unit", "frame"):
        if not text(data.get(key)):
            fault("MISSING", "file", f"{key!r} must be a sentence or a word")
    unit = data.get("unit")
    default_gap = DEFAULT_GAP.get(unit.strip().lower()) if text(unit) else None
    if text(unit) and default_gap is None:
        fault("UNIT", "file", f"unit must be mm, cm or m, not {unit!r}")
    if default_gap is None:
        default_gap = DEFAULT_GAP["mm"]
    parts = data.get("parts")
    if not isinstance(parts, list) or not parts:
        fault("SHAPE", "file", "'parts' must be a list with at least one part")
        return faults

    by_name, good_box = {}, set()
    for index, part in enumerate(parts):
        if not isinstance(part, dict):
            fault("SHAPE", f"parts[{index}]", "a part must be an object")
            continue
        name = part.get("name")
        if not isinstance(name, str) or not NAME.fullmatch(name):
            fault(
                "NAME",
                f"parts[{index}]",
                "name must be letters, digits and '_', starting with a letter",
            )
            continue
        if name in by_name:
            fault("DUPLICATE", name, "two parts have this name")
            continue
        by_name[name] = part
        for key in sorted(set(part) - PART):
            fault("FIELD", name, f"unknown field {key!r}")
        size_ok = triple(part.get("size")) and all(v > 0 for v in part["size"])
        if not size_ok:
            fault("SIZE", name, "size must be three numbers above 0")
        if not triple(part.get("at")):
            fault("AT", name, "at must be three numbers: the centre, in the object frame at rest")
        elif size_ok:
            good_box.add(name)
        if "parent" not in part:
            fault("PARENT", name, "write the parent, or null for the root")
        source = part.get("from")
        if not (
            isinstance(source, list)
            and len(source) == 3
            and all(isinstance(v, str) and v in FROM for v in source)
        ):
            fault(
                "FROM",
                name,
                "from must say observed, inferred or unknown for each of the three sizes",
            )
        elif part.get("critical") and "unknown" in source:
            fault("UNKNOWN", name, "a critical part has an unknown size: get a view or a measure")
        if not isinstance(part.get("critical"), bool):
            fault("CRITICAL", name, "critical must be true or false")
        if not text(part.get("unseen")):
            fault(
                "UNSEEN", name, "say what you assumed on the sides that the picture does not show"
            )
        if "max_gap" in part and not (number(part["max_gap"]) and part["max_gap"] >= 0):
            fault("GAP", name, "max_gap must be a number, 0 or more")

    roots = [n for n, p in by_name.items() if p.get("parent") is None]
    if len(roots) != 1 and len(by_name) == len(parts):  # a part left out above may be the root
        fault("ROOT", "file", f"need exactly one part with parent null, found {len(roots)}")
    for name, part in by_name.items():
        parent = part.get("parent")
        if parent is not None and (not isinstance(parent, str) or parent not in by_name):
            fault("PARENT", name, f"parent {parent!r} is not a part")

    reported = set()
    for start in by_name:
        chain, name = [], start
        while isinstance(name, str) and name in by_name and name not in chain:
            chain.append(name)
            name = by_name[name].get("parent")
        if isinstance(name, str) and name in chain:
            loop = chain[chain.index(name) :]
            if not reported.intersection(loop):
                fault("CYCLE", name, "parents go round: " + " -> ".join(loop + [name]))
                reported.update(loop)

    for name, part in by_name.items():
        parent = part.get("parent")
        parent = parent if isinstance(parent, str) else None
        raw = part.get("max_gap", default_gap)
        limit = raw if number(raw) and raw >= 0 else default_gap
        if "no_touch" in part and not text(part["no_touch"]):
            fault("TOUCH", name, "no_touch must give the reason")
        elif (
            parent in by_name and name in good_box and parent in good_box and "no_touch" not in part
        ):
            distance = gap(box(part), box(by_name[parent]))
            if distance > limit + 1e-9:
                fault(
                    "TOUCH",
                    name,
                    f"{distance:g} from {parent}, limit {limit:g}: move it or give no_touch",
                )

        if "hinge" in part and "slide" in part:
            fault(
                "MOTION", name, "one motion per part: add a small part between for the second one"
            )
        if ("hinge" in part or "slide" in part) and part.get("parent") is None:
            fault("MOTION", name, "the root does not move; give it a fixed parent part")
        for kind, allowed, limits_key in (
            ("hinge", HINGE, "limits_deg"),
            ("slide", SLIDE, "limits"),
        ):
            if kind not in part:
                continue
            motion = part[kind]
            if not isinstance(motion, dict):
                fault("MOTION", name, f"{kind} must be an object")
                continue
            for key in sorted(set(motion) - allowed):
                fault("FIELD", name, f"unknown field {kind}.{key!r}")
            if not unit_axis(motion.get("axis")):
                fault("AXIS", name, f"{kind}.axis must be three numbers with length 1")
            limits = motion.get(limits_key)
            if not ordered(limits):
                fault(
                    "LIMITS", name, f"{kind}.{limits_key} must be [low, high] with low below high"
                )
            elif not limits[0] <= 0 <= limits[1]:
                fault("LIMITS", name, f"{kind}.{limits_key} must hold 0, the rest pose")
            if motion.get("from") not in ("observed", "inferred"):
                fault("FROM", name, f"{kind}.from must be observed or inferred")
            if kind != "hinge":
                continue
            point = motion.get("point")
            if not triple(point):
                fault(
                    "HINGE", name, "hinge.point must be three numbers, in the object frame at rest"
                )
            elif "off_body" in motion:
                if not text(motion["off_body"]):
                    fault("HINGE", name, "hinge.off_body must give the reason")
            else:
                for other in (name, parent):
                    if other in good_box:
                        distance = point_gap(point, box(by_name[other]))
                        if distance > limit + 1e-9:
                            fault(
                                "HINGE",
                                name,
                                f"point is {distance:g} from {other}, limit {limit:g}: "
                                "move it, or write hinge.off_body and why",
                            )
    return faults


def main(argv):
    if len(argv) != 1:
        print("usage: check_parts.py parts.json", file=sys.stderr)
        return 2
    try:
        with open(argv[0], encoding="utf-8") as handle:
            data = json.load(handle, object_pairs_hook=_no_duplicate_keys)
    except (OSError, ValueError, RecursionError) as error:
        print(f"READ {argv[0]}: {error}", file=sys.stderr)
        return 2
    faults = check(data)
    for line in faults:
        print(line)
    print(
        f"{len(faults)} fault(s)"
        if faults
        else "OK: the list is consistent. This says nothing about the shape."
    )
    return 1 if faults else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

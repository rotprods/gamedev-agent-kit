#!/usr/bin/env python3
"""Find the faults of a public elevation grid before you model on it. Needs numpy.

  check_elevation.py data/terrain.json data/place.json --list faults.json
  check_elevation.py data/terrain.json data/place.json --fix data/terrain-fixed.json
  check_elevation.py ign.asc footprints.geojson --origin 40.424,-3.718 --fix ground.npy
  check_elevation.py dem.npy --step 2            row 0 is the north, the grid centred on x=0 y=0
  check_elevation.py data/terrain.json data/place.json --pair 40.4280,-3.7100,658.1,444.3

Grids: terrain.json of fetch_place.py, .npy, ESRI .asc, "x y z" .xyz, GeoTIFF .tif (needs Pillow,
north up, not rotated). Footprints: place.json, GeoJSON, or OSM JSON (ways only). --pair takes a
place known both as latitude, longitude and as your x, y, to find a wrong scale.

Finds: missing cells, spikes and pits, roofs kept as ground, pits in footprints, terraces of
rounding, a grid turned or shifted against its roofs, a wrong unit, a wrong scale. --fix writes a
copy (.json for a terrain.json input, else .npy) where only missing, spike, pit and roof cells are
filled from their border. Coordinates are metres, x east and y north.

Does NOT check: whether the heights are true. A turned or shifted grid shows only where it kept
roofs. Feet show only on kept roofs with a building height, or above 8850 m. A scale shows only
with --pair. Bad patches of more than 8 cells outside a footprint, and terraces that were smoothed
by resampling, a shift of a few cells and holes filled with 0 pass. A real mound, podium or sunken
yard that fills a footprint looks like a fault: look at the photo, then name it with --keep. On real
2 m grids, a flat city gave 5 faults in 347 footprints, and a town over a gorge 18 in 163.

Exit codes: 0 no fault, 1 faults found (also with --fix), 2 wrong use or cannot run.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOF, SPIKE = 2.5, 3.0  # metres; the spike limit also grows with the cell, as slopes do
BROKEN = 3  # a building must stand out this many times the unevenness of the ground round it
PATCH = 8  # the largest group of cells that is still a spike and not a landform


def local(lat, lon, lat0, lon0):
    """Metres east and north of the origin, as fetch_place.py counts them (WGS84)."""
    a, e2 = 6378137.0, 0.00669437999014
    w = math.sqrt(1 - e2 * math.sin(math.radians(lat0)) ** 2)
    north = math.radians(a * (1 - e2) / w**3)
    east = math.radians(a / w * math.cos(math.radians(lat0)))
    return (lon - lon0) * east, (lat - lat0) * north


def read_grid(path, step, origin):
    """z with row 0 in the south, the x, y of cell [0, 0], the cell size and a terrain.json."""
    kind, raw, nodata = path.suffix.lower(), None, None
    if kind == ".json":
        raw = json.loads(path.read_text())
        z = np.array(raw["z"], float)
        x0, y0, sx = float(raw["x0"]), float(raw["y0"]), float(raw["step"])
        sy, degrees = sx, False
    elif kind == ".npy":
        if not step:
            raise ValueError("an .npy grid has no cell size: give --step")
        z = np.load(path, allow_pickle=False).astype(float)[::-1]
        sx = sy = step
        x0, y0, degrees = -sx * (z.shape[1] - 1) / 2, -sy * (z.shape[0] - 1) / 2, False
    elif kind == ".asc":
        head, values = {}, []
        for line in path.read_text(encoding="latin-1").splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[0][0].isalpha():
                head[parts[0].lower()] = float(parts[1])
            else:
                values += map(float, parts)
        nc, nr = int(head["ncols"]), int(head["nrows"])
        z = np.array(values[: nc * nr]).reshape(nr, nc)[::-1]
        sx = sy = head["cellsize"]
        x0 = head["xllcenter"] if "xllcenter" in head else head["xllcorner"] + sx / 2
        y0 = head["yllcenter"] if "yllcenter" in head else head["yllcorner"] + sy / 2
        nodata, degrees = head.get("nodata_value"), sx < 0.01
    elif kind == ".xyz":
        points = np.loadtxt(path, ndmin=2)[:, :3]
        xs, ys = np.unique(points[:, 0]), np.unique(points[:, 1])
        sx, sy = np.diff(xs).min(), np.diff(ys).min()
        col, row = (points[:, 0] - xs[0]) / sx, (points[:, 1] - ys[0]) / sy
        if max(np.abs(col - col.round()).max(), np.abs(row - row.round()).max()) > 0.05:
            raise ValueError("the points are not on a regular grid")
        col, row = col.round().astype(int), row.round().astype(int)
        if (row.max() + 1) * (col.max() + 1) > 30_000_000:
            raise ValueError("the grid is too large")
        z = np.full((row.max() + 1, col.max() + 1), np.nan)
        z[row, col] = points[:, 2]
        x0, y0, degrees = xs[0], ys[0], sx < 0.01
    elif kind in (".tif", ".tiff"):
        from PIL import Image

        with Image.open(path) as image:
            tags, z = dict(image.tag_v2), np.array(image, float)[::-1]
        sx, sy = tags[33550][0], tags[33550][1]
        i, j, _, x, y, _ = tags[33922][:6]
        keys = tags.get(34735, ())
        is_point = any(keys[n] == 1025 and keys[n + 3] == 2 for n in range(4, len(keys) - 3, 4))
        point = 0.0 if is_point else 0.5  # where the tie point sits in its pixel
        x0, y0 = x + (point - i) * sx, y - (z.shape[0] - 1 + point - j) * sy
        nodata = float(str(tags[42113]).strip("\0 ")) if 42113 in tags else None
        degrees = sx < 0.01
    else:
        raise ValueError("unknown kind of grid: use .json, .npy, .asc, .xyz or .tif")
    sizes = degrees or (0.1 <= sx <= 1e4 and 0.1 <= sy <= 1e4)
    if z.ndim != 2 or min(z.shape) < 2 or not (sizes and abs(x0) + abs(y0) < 1e8):
        raise ValueError("this is not a grid of 2 by 2 cells or more, of 0.1 m to 10 km each")
    if degrees:
        lat0, lon0 = origin or (
            y0 + sy * (z.shape[0] - 1) / 2,
            x0 + sx * (z.shape[1] - 1) / 2,
        )
        x0, y0 = local(y0, x0, lat0, lon0)
        sx, sy = local(lat0 + sy, lon0 + sx, lat0, lon0)
    z = z.copy()
    z[~np.isfinite(z) | (z <= -1000) | (z == 32767) | (z == nodata)] = np.nan
    return z, x0, y0, sx, sy, raw


def read_footprints(data, origin):
    """(name, [rings], height) for each building that stands on the ground."""
    out = []
    if "buildings" in data:
        for b in data["buildings"]:
            if not (b.get("part") and b.get("of")) and not b.get("min_height"):
                rings = [b["outline"], *b.get("holes", [])]
                out.append((str(b.get("osm_id")), rings, b.get("height")))
    else:
        if not origin:
            raise ValueError("footprints in degrees need --origin lat,lon")
        if "features" in data:
            for n, f in enumerate(data["features"]):
                g = f.get("geometry") or {}
                polygons = {"Polygon": [g.get("coordinates")], "MultiPolygon": g.get("coordinates")}
                for rings in polygons.get(g.get("type"), []):
                    name = str(f.get("id") or (f.get("properties") or {}).get("@id") or n)
                    out.append(
                        (name, [[local(p[1], p[0], *origin) for p in r] for r in rings], None)
                    )
        else:
            nodes = {e["id"]: e for e in data["elements"] if e["type"] == "node"}
            for e in data["elements"]:
                if e["type"] == "way" and "building" in e.get("tags", {}):
                    ring = [local(nodes[i]["lat"], nodes[i]["lon"], *origin) for i in e["nodes"]]
                    out.append((f"way/{e['id']}", [ring], None))
    out = [(n, [np.array(r, float)[:, :2] for r in rings], h) for n, rings, h in out]
    if any(not np.isfinite(r).all() for _, rings, _ in out for r in rings):
        raise ValueError("a footprint has a point that is not a number")
    return out


def cover(rings, x, y):
    """Which cell centres are inside, by the even-odd rule, so holes stay out."""
    hit = np.zeros((len(y), len(x)), bool)
    for ring in rings:
        for (x1, y1), (x2, y2) in zip(ring, np.roll(ring, -1, 0), strict=True):
            if y1 != y2:
                cross = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
                hit ^= (((y1 > y) != (y2 > y))[:, None]) & (x[None, :] < cross[:, None])
    return hit


def grow(mask, cells):
    for _ in range(cells):
        p = np.pad(mask, 1)
        mask = mask | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return mask


def against_ground(z, inner, ring):
    """Height of the inner cells over a curved surface through the ring, without odd ring cells."""
    middle = np.argwhere(inner).mean(0)

    def terms(mask):  # second degree, so that a hill or a valley is not read as a building
        r, c = (np.argwhere(mask) - middle).T / 10
        return np.column_stack([np.ones(len(r)), c, r, c * c, c * r, r * r])

    a, v = terms(ring), z[ring]
    keep = np.ones(len(v), bool)
    for _ in range(4):
        plane = np.linalg.lstsq(a[keep], v[keep], rcond=None)[0]
        off = v - a @ plane
        keep = np.abs(off - np.median(off)) <= max(1.0, 2 * np.median(np.abs(off)))
    return z[inner] - terms(inner) @ plane


def fill(z, bad):
    """Give the bad cells a smooth surface from the cells around them (harmonic)."""
    out, known = z.copy(), ~bad
    out[bad] = np.nan
    while not known.all():
        p = np.pad(np.where(known, out, 0), 1)
        n = np.pad(known.astype(int), 1)
        total, count = (v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:] for v in (p, n))
        new = ~known & (count > 0)
        out[new] = total[new] / count[new]
        known |= new
    r, c = np.nonzero(bad)
    up, down = np.maximum(r - 1, 0), np.minimum(r + 1, z.shape[0] - 1)
    left, right = np.maximum(c - 1, 0), np.minimum(c + 1, z.shape[1] - 1)
    for _ in range(3000):
        new = (out[up, c] + out[down, c] + out[r, left] + out[r, right]) / 4
        moved, out[r, c] = np.abs(new - out[r, c]).max(), new
        if moved < 1e-4:
            break
    return out


def groups(mask):
    """Connected groups of cells, corners included."""
    left = set(zip(*(v.tolist() for v in np.nonzero(mask)), strict=True))
    while left:
        group = [left.pop()]
        for r, c in group:
            near = [(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
            group += [p for p in near if p in left]
            left.difference_update(near)
        yield group


def spikes(z, limit):
    """Small groups far from their surroundings on every side."""
    rows = []
    for start in range(0, z.shape[0], 200):  # in bands, so a large grid fits in memory
        band = np.pad(z, 2, mode="reflect", reflect_type="odd")[start : start + 204]
        windows = np.lib.stride_tricks.sliding_window_view(band, (5, 5))
        rows.append(np.median(windows, axis=(2, 3)))
    off = z - np.concatenate(rows)[: z.shape[0]]
    for sign in (1, -1):
        for group in groups(sign * off > limit):
            if len(group) > PATCH:
                continue
            members = set(group)
            steps = [
                sign * (z[r, c] - z[i, j])
                for r, c in group
                for i in range(max(r - 1, 0), min(r + 2, z.shape[0]))
                for j in range(max(c - 1, 0), min(c + 2, z.shape[1]))
                if (i, j) not in members
            ]
            if steps and min(steps) > limit / 2:
                yield sign, group, max(abs(off[p]) for p in group)


def misplaced(z, weights, rings, sx, sy, limit):
    """The turn or shift that puts raised cells under the footprints much better than none."""
    total = sum(weights)
    spectrum = np.conj(np.fft.rfft2(total))
    far = max(1, int(30 / min(sx, sy)))
    dr, dc = min(far, z.shape[0] // 3), min(far, z.shape[1] // 3)
    turns = {"as it is": z, "rows upside down": z[::-1], "columns mirrored": z[:, ::-1]}
    turns["turned 180 degrees"] = z[::-1, ::-1]
    if z.shape[0] == z.shape[1]:
        turns |= {"turned 90 degrees": np.rot90(z), "turned 270 degrees": np.rot90(z, 3)}
        turns |= {"x and y swapped": z.T, "mirrored on a diagonal": z[::-1, ::-1].T}
    now, best = float((total * z).sum()) / len(weights), (-math.inf,)
    for name, turned in turns.items():
        scores = np.fft.irfft2(np.fft.rfft2(turned) * spectrum, s=z.shape) / len(weights)
        for i in range(-dr, dr + 1):
            for j in range(-dc, dc + 1):
                if scores[i, j] > best[0]:
                    best = (scores[i, j], name, i, j, turned)
    score, name, i, j, turned = best
    if score < limit or score <= 1.8 * max(now, 0.3):
        return None
    moved = np.roll(turned, (-i, -j), (0, 1))
    agree = sum((w * moved).sum() > limit for w in weights)
    if agree * 3 < 2 * len(weights):
        return None
    return f"{name}, moved {j * sx:+.0f} m east and {i * sy:+.0f} m north"


def check(z, x0, y0, sx, sy, footprints, roof_limit, spike_limit, keep=()):
    """All the faults of the grid, and the cells that can be filled."""
    faults, bad = [], np.zeros(z.shape, bool)
    xs, ys = x0 + sx * np.arange(z.shape[1]), y0 + sy * np.arange(z.shape[0])

    def add(kind, mask, text, fixable=True, **more):
        r, c = np.nonzero(mask)
        x, y = round(float(xs[c].mean()), 2), round(float(ys[r].mean()), 2)
        faults.append({"kind": kind, "x": x, "y": y, "cells": len(r), "note": text, **more})
        if fixable:
            bad[mask] = True

    missing = np.isnan(z)
    if missing.all():
        add("missing", missing, "no cell has a value", False)
        return faults, bad
    if missing.any():
        add("missing", missing, "no value")
    if np.nanmax(np.abs(z)) > 9000:
        add("unit", np.abs(z) > 9000, "heights above 9000: not metres, or a wrong nodata", False)
        return faults, bad
    full = fill(z, missing) if missing.any() else z
    values = np.unique(np.round(z[~missing], 3))
    if len(values) >= 4:
        q = np.diff(values).min()
        k = (values - values[0]) / q
        level = min(np.mean(np.diff(full, axis=a) == 0) for a in (0, 1))  # flats, not a plane
        if q >= 0.45 and level >= 0.4 and np.abs(k - k.round()).max() * q < 0.01:
            add("terraces", ~missing, f"every height is a multiple of {q:.2f} m: rounded", False)
    slope = np.median(np.hypot(*np.gradient(full, sy, sx)))
    if slope > 1.5:
        add("unit", ~missing, f"half the ground is steeper than {slope:.1f}: not metres", False)
    taken, inners = np.zeros(z.shape, bool), []
    for name, rings, height in footprints:
        points = np.concatenate(rings)
        if (points.max(0) < (xs[0], ys[0])).any() or (points.min(0) > (xs[-1], ys[-1])).any():
            faults.append(
                {"kind": "outside", "x": float(points[0, 0]), "y": float(points[0, 1])}
                | {"cells": 0, "note": f"{name} is outside the grid: wrong origin or frame"}
            )
            continue
        mask = cover(rings, xs, ys)
        taken |= mask
        inners.append((name, mask, height))
    near = grow(taken, 1)
    found, weights, unsure, skipped = [], [], [], 0
    reach = max(3, round(6 / min(sx, sy)))
    for name, inner, height in inners:
        ring = grow(inner, 1 + reach) & ~near
        if ring.sum() < 12:
            ring = grow(inner, 1 + 3 * reach) & ~near
        if not inner.any() or ring.sum() < 12:
            skipped += 1
            continue
        over = against_ground(full, inner, ring)
        rough = np.percentile(np.abs(against_ground(full, ring, ring)), 80)
        weights.append(inner / inner.sum() - ring / ring.sum())
        for kind, sign in (("roof", 1), ("pit", -1)):
            if name not in keep and np.mean(sign * over > roof_limit) >= 0.25:
                mask = np.zeros(z.shape, bool)
                mask[inner] = sign * over > roof_limit / 2
                lift = float(np.median(over[sign * over > roof_limit / 2]))
                if abs(lift) < BROKEN * rough:  # terraces and cliffs do this too
                    unsure.append(f"{name} {lift:+.1f} m")
                    continue
                for _ in range(2):  # resampling spreads a roof past its outline
                    spill = grow(mask, 1) & ~inner & ~mask
                    if spill.any():
                        high = sign * against_ground(full, spill, ring) > roof_limit / 2
                        mask[spill] = high
                found.append((kind, name, mask, lift, height))
    if skipped:
        print(f"note: {skipped} footprints not checked: under one cell, or no free ground around")
    if unsure:
        print(
            f"note: ground too broken to tell a building from a terrace, look: {', '.join(unsure)}"
        )
    where = None
    if len(weights) >= 3:
        where = misplaced(full - np.median(full), weights, footprints, sx, sy, roof_limit)
    if where:
        add("turned", taken, f"grid turned or shifted: it fits the footprints if {where}", False)
    else:
        for kind, name, mask, lift, _ in found:
            what = "a roof kept as ground" if kind == "roof" else "a pit in the footprint"
            add(kind, mask, f"{name}: {what}, {lift:+.1f} m from the ground around", id=name)
        ratios = [lift / h for k, _, _, lift, h in found if k == "roof" and h]
        if len(ratios) >= 3 and 2.8 < np.median(ratios) < 3.8:
            text = f"roofs are {np.median(ratios):.1f} times the building heights: feet?"
            add("unit", taken, text, False)
    rest = fill(full, bad) if bad.any() else full
    for sign, group, size in spikes(rest, spike_limit or max(SPIKE, max(sx, sy))):
        mask = np.zeros(z.shape, bool)
        mask[tuple(zip(*group, strict=True))] = True
        word = "spike" if sign > 0 else "pit"
        add(word, mask, f"{size:.1f} m {'above' if sign > 0 else 'below'} the cells around")
    return faults, bad


def scale_faults(pairs, origin):
    if pairs and not origin:
        raise ValueError("--pair needs the origin: give --origin lat,lon or a place.json")
    for lat, lon, x, y in pairs:
        true = local(lat, lon, *origin)
        ratios = [got / t for got, t in zip((x, y), true, strict=True) if abs(t) >= 50]
        if not ratios:
            raise ValueError("--pair needs a point at least 50 m east or north of the origin")
        if any(abs(r - 1) > 0.002 for r in ratios):
            text = f"scale: x, y is {x:.1f}, {y:.1f} and should be {true[0]:.1f}, {true[1]:.1f}."
            text += " Do not use one number of metres per degree (111320, 110574) everywhere"
            yield {"kind": "scale", "x": x, "y": y, "cells": 0, "note": text}


def numbers(count):
    def read(text):
        values = [float(v) for v in text.split(",")]
        if len(values) != count or not all(map(math.isfinite, values)):
            raise argparse.ArgumentTypeError(f"give {count} numbers with commas")
        return values

    return read


def positive(text):
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError("give a number above 0")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("grid", type=Path)
    parser.add_argument("footprints", type=Path, nargs="?")
    parser.add_argument("--step", type=positive, help="metres for each cell of an .npy grid")
    parser.add_argument("--origin", type=numbers(2), help="lat,lon of x=0 y=0")
    parser.add_argument("--fix", type=Path, help="write a corrected copy here")
    parser.add_argument("--list", type=Path, help="write the faults here, as JSON")
    parser.add_argument("--pair", type=numbers(4), action="append", default=[], help="lat,lon,x,y")
    parser.add_argument("--keep", nargs="+", default=[], help="footprints you looked at: right")
    parser.add_argument("--roof", type=positive, default=ROOF, help="metres (2.5)")
    parser.add_argument("--spike", type=positive, help="metres (3, or the cell size if larger)")
    try:
        o = parser.parse_args(argv)
    except SystemExit as error:
        return int(error.code or 0)

    current = o.footprints or o.grid
    try:
        data = json.loads(o.footprints.read_text()) if o.footprints else {}
        place = data.get("origin") or {}
        origin = o.origin or ([place["lat"], place["lon"]] if place else None)
        footprints = read_footprints(data, origin) if o.footprints else []
        if o.footprints and not footprints:
            if "buildings" not in data:
                raise ValueError("no building footprint in it")
            print("note: no building footprint, so roofs and placing are not checked")
        unknown = set(o.keep) - {name for name, _, _ in footprints}
        if unknown:
            raise ValueError(f"--keep: no footprint named {', '.join(sorted(unknown))}")
        current = o.grid
        z, x0, y0, sx, sy, raw = read_grid(o.grid, o.step, origin)
        if o.fix:
            wanted = ".json" if raw else ".npy"
            if o.fix.suffix.lower() != wanted:
                raise ValueError(f"--fix for this grid writes a {wanted} file")
            if o.fix.resolve() in (o.grid.resolve(), current.resolve()) or (
                o.fix.exists() and o.fix.samefile(o.grid)
            ):
                raise ValueError("--fix must not write over the original")
        faults, bad = check(z, x0, y0, sx, sy, footprints, o.roof, o.spike, o.keep)
        faults += scale_faults(o.pair, origin)
        height = place.get("elevation")
        if height is not None and not -430 <= height <= 8850:
            text = f"the origin is at {height} m: no land is there, so not metres"
            faults.append({"kind": "unit", "x": 0, "y": 0, "cells": 0, "note": text})
        if o.list:
            o.list.write_text(json.dumps(faults, indent=1) + "\n")
        fixed = None
        if o.fix and bad.any() and not any(f["kind"] in ("turned", "unit") for f in faults):
            fixed = fill(np.where(np.isnan(z), 0, z), bad)
            if raw:
                out = np.array(raw["z"], float)
                out[bad] = np.round(fixed[bad], 3)
                o.fix.write_text(json.dumps(raw | {"z": out.tolist()}))
            else:
                np.save(o.fix, fixed[::-1])
    except Exception as error:  # files of others break in many ways, and none may pass
        print(f"Cannot check {current.name}: {type(error).__name__}: {error}")
        return 2

    for f in faults:
        print(f"{f['kind']}: {f['cells']} cells at x={f['x']} y={f['y']}: {f['note']}")
    if fixed is not None:
        print(f"{int(bad.sum())} cells filled from their border: {o.fix}")
    elif o.fix:
        print("No corrected copy: nothing to fill, or the unit or the placing is wrong")
    print(f"{len(faults)} faults" if faults else "No fault found")
    return int(bool(faults))


if __name__ == "__main__":
    sys.exit(main())

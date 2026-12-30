#!/usr/bin/env python3
"""Download open data for a real place and write it in metres around one origin.

    python3 fetch_place.py --lat 40.42404 --lon -3.71776 --radius 150 --out my-project/data

Writes place.json (buildings, roads, trees), terrain.json, ortho.jpg where there is one, and
sources.json. x is east, y is north, z is metres above the ground at the origin.

Terrain is the 2 m model of the IGN in Spain and the global Terrain Tiles elsewhere. Building
heights come from OpenStreetMap tags. Your own classified .laz files (--laz) replace both (this
needs `pip install laspy lazrs pyproj numpy`). A height nobody measured is null, never a guess.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from pathlib import Path

AGENT = "real-place-modeler/0.1"
OVERPASS = "https://overpass-api.de/api/interpreter"
OSM_API = "https://api.openstreetmap.org/api/0.6/map.json"
IGN_WCS = "https://servicios.idee.es/wcs-inspire/mdt"
IGN_WMS = "https://www.ign.es/wms-inspire/pnoa-ma"
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium"
FLOOR = 3.2  # metres for each level, used only when OSM gives levels and no height
IGN_CREDIT = "© Instituto Geográfico Nacional de España"


def get(url: str, data: bytes | None = None, tries: int = 2) -> bytes:
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(request, timeout=90) as answer:
                return answer.read()
        except (urllib.error.URLError, OSError):
            if attempt == tries - 1:
                raise
            time.sleep(3)
    raise RuntimeError("unreachable")


class Frame:
    """Local metres around an origin. Good to a few centimetres over a few kilometres."""

    def __init__(self, lat: float, lon: float):
        self.lat, self.lon = lat, lon
        a, e2 = 6378137.0, 0.00669437999014
        s = math.sin(math.radians(lat))
        w = math.sqrt(1 - e2 * s * s)
        self.my = math.radians(1) * a * (1 - e2) / w**3
        self.mx = math.radians(1) * a / w * math.cos(math.radians(lat))

    def xy(self, lat: float, lon: float) -> tuple[float, float]:
        return (lon - self.lon) * self.mx, (lat - self.lat) * self.my

    def ll(self, x: float, y: float) -> tuple[float, float]:
        return self.lat + y / self.my, self.lon + x / self.mx

    def box(self, r: float) -> tuple[float, float, float, float]:
        """south, west, north, east"""
        return (*self.ll(-r, -r), *self.ll(r, r))


class Raster:
    """Rows go from north to south. `where` turns lat, lon into column, row of a pixel centre."""

    def __init__(self, rows, where):
        self.rows, self.where = rows, where

    def at(self, lat: float, lon: float) -> float:
        col, row = self.where(lat, lon)
        col = min(max(col, 0), len(self.rows[0]) - 1.001)
        row = min(max(row, 0), len(self.rows) - 1.001)
        c, r = int(col), int(row)
        fc, fr = col - c, row - r
        top = self.rows[r][c] * (1 - fc) + self.rows[r][c + 1] * fc
        low = self.rows[r + 1][c] * (1 - fc) + self.rows[r + 1][c + 1] * fc
        return top * (1 - fr) + low * fr


def read_asc(text: str) -> Raster:
    head, values = {}, []
    for line in text[text.index("ncols") :].splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0][0].isalpha():
            head[parts[0].lower()] = float(parts[1])
        else:
            try:
                values += [float(p) for p in parts]
            except ValueError:  # the closing line of the multipart answer
                break
    nc, nr = int(head["ncols"]), int(head["nrows"])
    if len(values) < nc * nr:
        raise ValueError("the elevation grid is cut short")
    rows = [values[i * nc : (i + 1) * nc] for i in range(nr)]
    if min(map(min, rows)) < -500:
        raise ValueError("the elevation grid has holes here")
    cell = head["cellsize"]
    west, north = head["xllcorner"], head["yllcorner"] + nr * cell
    return Raster(rows, lambda la, lo: ((lo - west) / cell - 0.5, (north - la) / cell - 0.5))


def read_png(data: bytes) -> tuple[int, int, int, bytearray]:
    """Width, height, channels and pixels of an 8 bit RGB or RGBA image without interlace."""
    pos, body, head = 8, b"", None
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos : pos + 8])
        chunk = data[pos + 8 : pos + 8 + size]
        head = chunk if kind == b"IHDR" else head
        body += chunk if kind == b"IDAT" else b""
        pos += 12 + size
    w, h, depth, colour, _, _, lace = struct.unpack(">IIBBBBB", head)
    if depth != 8 or colour not in (2, 6) or lace:
        raise ValueError("unsupported PNG")
    n = 3 if colour == 2 else 4
    raw, stride, out, last = zlib.decompress(body), w * n, bytearray(), bytearray(w * n)
    for y in range(h):
        kind = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)])
        for i in range(stride):
            left = line[i - n] if i >= n else 0
            up, corner = last[i], last[i - n] if i >= n else 0
            if kind == 1:
                add = left
            elif kind == 2:
                add = up
            elif kind == 3:
                add = (left + up) // 2
            elif kind == 4:
                p = left + up - corner
                a, b, c = abs(p - left), abs(p - up), abs(p - corner)
                add = left if a <= b and a <= c else up if b <= c else corner
            else:
                add = 0
            line[i] = (line[i] + add) & 255
        out += line
        last = line
    return w, h, n, out


def ign_terrain(frame: Frame, r: float) -> Raster:
    s, w, n, e = frame.box(r + 20)
    query = [
        ("service", "WCS"),
        ("version", "2.0.1"),
        ("request", "GetCoverage"),
        ("coverageId", "Elevacion4258_2"),
        ("subset", f"Lat({s:.7f},{n:.7f})"),
        ("subset", f"Long({w:.7f},{e:.7f})"),
        ("format", "application/asc"),
    ]
    return read_asc(get(f"{IGN_WCS}?{urllib.parse.urlencode(query)}").decode("latin-1"))


def tile_terrain(frame: Frame, r: float, zoom: int = 14) -> Raster:
    size = 256 * 2**zoom

    def pixel(lat: float, lon: float) -> tuple[float, float]:
        y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2
        return (lon + 180) / 360 * size, y * size

    s, w, n, e = frame.box(r + 40)
    (left, top), (right, low) = pixel(n, w), pixel(s, e)
    cols = range(int(left // 256), int(right // 256) + 1)
    rows: list[list[float]] = []
    for ty in range(int(top // 256), int(low // 256) + 1):
        block: list[list[float]] = [[] for _ in range(256)]
        for tx in cols:
            wide, high, ch, px = read_png(get(f"{TILES}/{zoom}/{tx}/{ty}.png"))
            for y in range(high):
                for i in range(y * wide * ch, (y + 1) * wide * ch, ch):
                    block[y].append(px[i] * 256 + px[i + 1] + px[i + 2] / 256 - 32768)
        rows += block
    x0, y0 = cols[0] * 256, int(top // 256) * 256

    def where(lat: float, lon: float) -> tuple[float, float]:
        x, y = pixel(lat, lon)
        return x - x0 - 0.5, y - y0 - 0.5

    return Raster(rows, where)


def osm(frame: Frame, r: float) -> tuple[list[dict], str]:
    s, w, n, e = frame.box(r)
    box = f"{s:.7f},{w:.7f},{n:.7f},{e:.7f}"
    query = (
        f"[out:json][timeout:60][bbox:{box}];"
        "(nwr[building];nwr['building:part'];way[highway];node[natural=tree];"
        "nwr[natural=water];nwr[leisure=swimming_pool];nwr[amenity=fountain];way[barrier];"
        ");(._;>;);out body;"
    )
    try:
        body = urllib.parse.urlencode({"data": query}).encode()
        return json.loads(get(OVERPASS, body, tries=1))["elements"], "Overpass API"
    except (urllib.error.URLError, OSError, ValueError) as error:
        if r > 600:
            raise
        print(f"Overpass did not answer ({error}); using the OpenStreetMap API", file=sys.stderr)
    url = f"{OSM_API}?bbox={w:.7f},{s:.7f},{e:.7f},{n:.7f}"
    return json.loads(get(url))["elements"], "OpenStreetMap API"


def number(text: str | None) -> float | None:
    """'12', '12.5 m' and '40 ft' in metres. None when it is not a plain number."""
    parts = (text or "").replace(",", ".").replace("'", " ft").split()
    try:
        value = float(parts[0].removesuffix("m"))
    except (IndexError, ValueError):
        return None
    return value * 0.3048 if parts[1:] == ["ft"] else value


def rings(ways: list[list[int]]) -> list[list[int]]:
    """Join open ways end to end into closed rings. What does not close is dropped."""
    todo, done = [list(w) for w in ways if len(w) > 1], []
    while todo:
        ring = todo.pop()
        while ring[0] != ring[-1]:
            for i, way in enumerate(todo):
                if ring[-1] in (way[0], way[-1]):
                    ring += (way if way[0] == ring[-1] else way[::-1])[1:]
                    todo.pop(i)
                    break
            else:
                break
        if ring[0] == ring[-1] and len(ring) > 3:
            done.append(ring[:-1])
    return done


def height_of(tags: dict) -> tuple[float | None, str]:
    value = number(tags.get("height"))
    if value:
        return value, "osm height"
    levels = number(tags.get("building:levels"))
    if levels:
        return round((levels + (number(tags.get("roof:levels")) or 0)) * FLOOR, 2), "osm levels"
    return None, "unknown"


def read_osm(elements: list[dict], frame: Frame) -> dict:
    nodes = {e["id"]: e for e in elements if e["type"] == "node"}
    ways = {e["id"]: e for e in elements if e["type"] == "way"}

    def line(ids: list[int]) -> list[list[float]]:
        points = [frame.xy(nodes[i]["lat"], nodes[i]["lon"]) for i in ids if i in nodes]
        return [[round(x, 3), round(y, 3)] for x, y in points]

    def rings_of(item: dict) -> tuple[list, list]:
        if item["type"] == "way":
            return rings([item["nodes"]]), []
        parts: dict[str, list] = {"outer": [], "inner": []}
        for m in item["members"]:
            role = m["role"] or "outer"
            if m["type"] == "way" and m["ref"] in ways and role in parts:
                parts[role].append(ways[m["ref"]]["nodes"])
        return rings(parts["outer"]), rings(parts["inner"])

    buildings, roads, areas, barriers = [], [], [], []
    for item in elements:
        tags = item.get("tags", {})
        kind = area_kind(tags)
        if kind and item["type"] != "node":
            outer, inner = rings_of(item)
            for outline in filter(lambda points: len(points) > 2, map(line, outer)):
                holes = [h for h in map(line, inner) if len(h) > 2 and inside(h[0], outline)]
                area = {"osm_id": f"{item['type']}/{item['id']}", "kind": kind}
                areas.append(area | {"name": tags.get("name"), "outline": outline, "holes": holes})
        elif item["type"] == "way" and "barrier" in tags:
            wall = {"osm_id": f"way/{item['id']}", "kind": tags["barrier"]}
            wall |= {"height": number(tags.get("height")), "line": line(item["nodes"])}
            barriers.append(wall)
        elif item["type"] == "way" and "highway" in tags:
            road = {"osm_id": f"way/{item['id']}", "kind": tags["highway"]}
            road |= {"name": tags.get("name"), "width": number(tags.get("width"))}
            roads.append(road | {"surface": tags.get("surface"), "line": line(item["nodes"])})
        if not ("building" in tags or "building:part" in tags) or item["type"] == "node":
            continue
        outer, inner = rings_of(item)
        height, source = height_of(tags)
        for number_of, ring in enumerate(outer):
            outline = line(ring)
            if len(outline) < 3:
                continue
            suffix = f"#{number_of}" if len(outer) > 1 else ""
            holes = [h for h in map(line, inner) if len(h) > 2 and inside(h[0], outline)]
            buildings.append(
                {
                    "osm_id": f"{item['type']}/{item['id']}{suffix}",
                    "name": tags.get("name"),
                    "part": "building" not in tags,
                    "of": None,  # for a part, the building that it belongs to
                    "outline": outline,
                    "holes": holes,
                    "height": height,
                    "height_source": source,
                    "min_height": number(tags.get("min_height")) or 0,
                    "tags": tags,
                }
            )
    whole = [b for b in buildings if not b["part"]]
    for item in buildings:
        if item["part"]:
            middle = centre(item["outline"])
            item["of"] = next((b["osm_id"] for b in whole if inside(middle, b["outline"])), None)
    parts_of_others = [b for b in buildings if b["part"] and b["height"]]
    for item in buildings:  # a building without a height takes the one of its tallest part
        if item["height"] is None:
            found = [p for p in parts_of_others if inside(centre(p["outline"]), item["outline"])]
            if found:
                tallest = max(found, key=lambda p: p["height"])
                item["height"], item["height_source"] = tallest["height"], tallest["height_source"]
    trees = [
        {
            "at": line([n["id"]])[0],
            "height": number(n["tags"].get("height")),
            "species": n["tags"].get("species") or n["tags"].get("genus"),
        }
        for n in nodes.values()
        if n.get("tags", {}).get("natural") == "tree"
    ]
    lists = {"buildings": buildings, "roads": roads, "trees": trees}
    return lists | {"areas": areas, "barriers": barriers}


def area_kind(tags: dict) -> str | None:
    if tags.get("natural") == "water" or tags.get("leisure") == "swimming_pool":
        return "water"
    if tags.get("amenity") == "fountain":
        return "fountain"
    if "highway" in tags and tags.get("area") == "yes":
        return "paved"
    return None


def centre(ring) -> tuple[float, float]:
    return sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)


def inside(point, ring) -> bool:
    x, y, hit = point[0], point[1], False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1], strict=True):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def read_lidar(files: list[Path], epsg: int | None, frame: Frame, reach: float):
    """Rows of x, y, z, class for ground (2) and buildings (6) within `reach` metres."""
    missing = "Reading LiDAR needs: pip install laspy lazrs pyproj numpy"
    try:
        import laspy
        import numpy as np
        from pyproj import Transformer
    except ImportError as error:
        raise SystemExit(f"{missing} ({error})") from error

    clouds = [np.empty((0, 4))]
    for file in files:
        try:
            with laspy.open(file) as source:
                crs = epsg or source.header.parse_crs()
                if crs is None:
                    raise SystemExit(f"{file}: no coordinate system inside, pass --laz-epsg")
                # A compound CRS also moves the heights, so x and y are converted alone.
                to_ll = Transformer.from_crs(crs, 4326, always_xy=True)
                for points in source.chunk_iterator(2_000_000):
                    kind = np.asarray(points.classification)
                    keep = (kind == 2) | (kind == 6)
                    east, north = np.asarray(points.x)[keep], np.asarray(points.y)[keep]
                    lon, lat = to_ll.transform(east, north)
                    x, y = (lon - frame.lon) * frame.mx, (lat - frame.lat) * frame.my
                    near = (np.abs(x) < reach) & (np.abs(y) < reach)
                    z = np.asarray(points.z)[keep]
                    clouds.append(np.column_stack([x, y, z, kind[keep]])[near])
        except laspy.errors.LaspyException as error:
            raise SystemExit(f"{file}: {error}. {missing}") from error
    return np.concatenate(clouds)


def fill_holes(grid):
    """Fill the empty cells (nan) of a grid from the cells around them, smoothly."""
    import numpy as np

    empty = np.isnan(grid)
    if not empty.any():
        return grid
    rows, cols = grid.shape
    # Halve the grid until no cell is empty, and use that rough answer as the start.
    padded = np.pad(grid, ((0, rows % 2), (0, cols % 2)), constant_values=np.nan)
    blocks = padded.reshape(padded.shape[0] // 2, 2, padded.shape[1] // 2, 2)
    count = (~np.isnan(blocks)).sum((1, 3))
    small = np.where(count > 0, np.nansum(blocks, (1, 3)) / np.maximum(count, 1), np.nan)
    rough = fill_holes(small).repeat(2, 0).repeat(2, 1)[:rows, :cols]
    out = np.where(empty, rough, grid)
    r, c = np.nonzero(empty)
    up, down = np.maximum(r - 1, 0), np.minimum(r + 1, rows - 1)
    left, right = np.maximum(c - 1, 0), np.minimum(c + 1, cols - 1)
    for _ in range(100):
        out[r, c] = (out[up, c] + out[down, c] + out[r, left] + out[r, right]) / 4
    return out


def lidar_terrain(cloud, frame: Frame, r: float, step: float = 2.0) -> Raster | None:
    """Median ground in each cell. None if less than half of the cells have ground."""
    import numpy as np

    ground = cloud[cloud[:, 3] == 2]
    half = int(r / step) + 2  # cells on each side of the origin
    size = 2 * half + 1
    col = np.rint(ground[:, 0] / step).astype(int) + half
    row = half - np.rint(ground[:, 1] / step).astype(int)
    ok = (col >= 0) & (col < size) & (row >= 0) & (row < size)
    cell, z = (row * size + col)[ok], ground[ok, 2]
    order = np.lexsort((z, cell))
    cells, first, count = np.unique(cell[order], return_index=True, return_counts=True)
    grid = np.full(size * size, np.nan)
    grid[cells] = z[order][first + count // 2]
    grid = grid.reshape(size, size)
    if np.isnan(grid[2:-2, 2:-2]).mean() > 0.5:
        return None

    def where(lat: float, lon: float) -> tuple[float, float]:
        x, y = frame.xy(lat, lon)
        return x / step + half, half - y / step

    return Raster(fill_holes(grid).tolist(), where)


def lidar_heights(cloud, buildings: list) -> int:
    """Roof (P90 of class 6) minus ground (P10 of class 2 within 3 m of the walls), and the top.

    Not for the parts of a building. LiDAR sees the highest surface, so a mapped part that lies
    under another one would get the height of the roof above it. A part that belongs to no building
    counts as one, if it does not share its place with another of them.
    """
    import numpy as np

    def middle(item):
        return [sum(p[i] for p in item["outline"]) / len(item["outline"]) for i in (0, 1)]

    done = 0
    alone = [b for b in buildings if b.get("part") and not b.get("of")]
    for item in buildings:
        if item.get("part") and (
            item.get("of")
            or any(
                inside(middle(b), item["outline"]) or inside(middle(item), b["outline"])
                for b in alone
                if b is not item
            )
        ):
            continue
        ring = np.array(item["outline"])
        low, high = ring.min(0) - 3, ring.max(0) + 3
        box = cloud[((cloud[:, :2] > low) & (cloud[:, :2] < high)).all(1)]
        hit = np.zeros(len(box), bool)
        for (x1, y1), (x2, y2) in zip(ring, np.roll(ring, -1, 0), strict=True):
            if y1 != y2:
                cross = (x2 - x1) * (box[:, 1] - y1) / (y2 - y1) + x1
                hit ^= ((y1 > box[:, 1]) != (y2 > box[:, 1])) & (box[:, 0] < cross)
        roof, ground = box[hit & (box[:, 3] == 6), 2], box[~hit & (box[:, 3] == 2), 2]
        if len(roof) < 10 or len(ground) < 3:
            continue
        base = np.percentile(ground, 10)
        eaves, height, top = (float(v - base) for v in np.percentile(roof, [10, 90, 99.5]))
        if height <= (item.get("min_height") or 0):
            continue
        item["height"], item["eaves"], item["top"] = (
            round(height, 2),
            round(eaves, 2),
            round(top, 2),
        )
        item["height_source"] = "lidar"
        done += 1
        parts = [
            p for p in buildings if p.get("of") and p["of"] == item.get("osm_id") and p["height"]
        ]
        tallest = max(parts, key=lambda p: p["height"], default=None)
        if tallest and abs(tallest["height"] - top) > 1:
            print(
                f"{tallest['osm_id']}: {tallest['height']} m on the map, and the LiDAR finds "
                f"{top:.1f} m for the top of {item['osm_id']}. Check which one is right",
                file=sys.stderr,
            )
    return done


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument("--lon", type=float, required=True)
    parser.add_argument("--radius", type=float, default=150, help="metres, half the side (150)")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--laz", type=Path, nargs="*", default=[], help="classified .laz files")
    parser.add_argument("--laz-epsg", type=int, help="when the files do not say it")
    args = parser.parse_args()
    if not 20 <= args.radius <= 3000:
        parser.error("--radius must be between 20 and 3000 metres")
    args.out.mkdir(parents=True, exist_ok=True)
    frame, r = Frame(args.lat, args.lon), args.radius
    today = datetime.date.today().isoformat()
    sources = []

    def source(what: str, where: str, licence: str, credit: str) -> None:
        row = {"what": what, "where": where, "licence": licence, "credit": credit}
        sources.append(row | {"date": today})

    in_spain = 27 < args.lat < 44.5 and -18.5 < args.lon < 4.8
    elements, service = osm(frame, r)
    found = read_osm(elements, frame)
    raster, step = None, 2.0
    if args.laz:
        corners = [abs(v) for b in found["buildings"] for p in b["outline"] for v in p]
        cloud = read_lidar(args.laz, args.laz_epsg, frame, max([r + 10, *corners]) + 3)
        raster = lidar_terrain(cloud, frame, r, max(step, r / 250))
        if raster is None:
            print("The LiDAR ground covers less than half of the area: not used", file=sys.stderr)
        else:
            source(
                "terrain, ground points of the LiDAR", "files from the user", "check it", "check it"
            )
    if raster is None and in_spain:
        try:
            raster = ign_terrain(frame, r)
            source("terrain, 2 m grid", IGN_WCS, "CC BY 4.0", IGN_CREDIT)
        except (urllib.error.URLError, OSError, ValueError) as error:
            print(f"No IGN terrain here ({error}); using the global tiles", file=sys.stderr)
    if raster is None:
        raster, step = tile_terrain(frame, r), 5.0
        source(
            "terrain, global tiles (often 10 to 30 m data, smoothed)",
            TILES,
            "see https://github.com/tilezen/joerd/blob/master/docs/attribution.md",
            "Mapzen Terrain Tiles and their sources",
        )
    step = max(step, r / 250)
    count = int(2 * r / step) + 1
    z0 = raster.at(args.lat, args.lon)
    grid = [
        [round(raster.at(*frame.ll(-r + i * step, -r + j * step)) - z0, 3) for i in range(count)]
        for j in range(count)
    ]
    terrain = {"x0": -r, "y0": -r, "step": step, "n": count, "z": grid}
    (args.out / "terrain.json").write_text(json.dumps(terrain))

    place = {
        "origin": {"lat": args.lat, "lon": args.lon, "elevation": round(z0, 2)},
        "radius": r,
        "terrain_source": sources[0]["what"],
    }
    place |= found
    source(
        "buildings, roads, water, walls, trees", service, "ODbL 1.0", "© OpenStreetMap contributors"
    )

    if in_spain:
        s, w, n, e = frame.box(r)
        pixels = min(4000, int(2 * r / 0.25))
        query = {
            "SERVICE": "WMS",
            "VERSION": "1.1.1",
            "REQUEST": "GetMap",
            "LAYERS": "OI.OrthoimageCoverage",
            "STYLES": "",
            "SRS": "EPSG:4326",
            "BBOX": f"{w:.7f},{s:.7f},{e:.7f},{n:.7f}",
            "WIDTH": pixels,
            "HEIGHT": pixels,
            "FORMAT": "image/jpeg",
        }
        try:
            image = get(f"{IGN_WMS}?{urllib.parse.urlencode(query)}")
            if not image.startswith(b"\xff\xd8"):
                raise ValueError("the answer is not a picture")
            (args.out / "ortho.jpg").write_bytes(image)
            place["ortho"] = "ortho.jpg"
            source("aerial photo (PNOA)", IGN_WMS, "CC BY 4.0", IGN_CREDIT)
        except (urllib.error.URLError, OSError, ValueError) as error:
            print(f"No aerial photo ({error})", file=sys.stderr)

    if args.laz:
        done = lidar_heights(cloud, place["buildings"])
        whole = sum(not (b["part"] and b["of"]) for b in place["buildings"])
        print(f"LiDAR gave a height to {done} of {whole} buildings. Mapped parts keep their own")
        source("building heights", "LiDAR files from the user", "check it", "check it")

    (args.out / "place.json").write_text(json.dumps(place, ensure_ascii=False, indent=1))
    (args.out / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1))
    listed = args.out.resolve().parent / "SOURCES.md"
    if listed.is_file():  # made by new_project.py: add the rows that are not there yet
        text = listed.read_text(encoding="utf-8").rstrip() + "\n"
        for row in sources:
            start = f"| {row['what']} | {row['where']} |"
            if start not in text:
                text += (
                    f"{start} {row['credit']} | {row['licence']} | {row['date']} | see licence |\n"
                )
        listed.write_text(text, encoding="utf-8")
    kinds: dict[str, int] = {}
    for item in place["buildings"]:
        kinds[item["height_source"]] = kinds.get(item["height_source"], 0) + 1
    heights = [z for row in grid for z in row]
    print(f"terrain  {sources[0]['what']}, from {min(heights):.1f} to {max(heights):.1f} m")
    print(
        f"found    {len(place['buildings'])} buildings, {len(place['roads'])} roads, "
        f"{len(place['areas'])} water and paved areas, {len(place['barriers'])} walls and fences, "
        f"{len(place['trees'])} trees"
    )
    print(f"heights  {kinds}")
    print(f"photo    {place.get('ortho', 'none: ask the user for a satellite image')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

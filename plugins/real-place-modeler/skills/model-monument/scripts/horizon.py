#!/usr/bin/env python3
"""The hills behind a photo are a ruler: they say where the camera looks and how high it was.

    python3 horizon.py draw --dem near.tif far.tif --at E N --height 131 --out hills.png
    python3 horizon.py angle --dem near.tif far.tif --at E N --azimuth 27 29.5 --height 140 155 172
    python3 horizon.py solve --dem near.tif far.tif --at E N --height 140 --size 1600 900 \\
        --hill 210 402 27.6 --hill 890 377 48.1 --hill 1204 390 57.0 --hill 1410 371 62.8

"draw" shows the skyline all around, 0 to 360 degrees in two rows. Find by eye the outline of the
photo and read the azimuth.
"angle" gives the angle of the skyline for each camera height. Keep the height whose angle matches
the photo. In the photo of a level camera it is atan((horizon_row - hill_row) / focal_in_pixels).
"solve" gives direction, tilt, width of view and height of the camera from hill tops: column, row
and azimuth of each one. Take the azimuths from "draw". Give four or more, with at least one near
(1 to 6 km) and one far: with far hills only, 20 m of height move them 0.08 degrees and the height
is a guess. Do not use it on a photo that was cut. The margin counts the reading of the pixels, and
not an error in E N: look at how much each top misses.

The height maps are GeoTIFF in metres, in the same projected system as E N, with heights above the
sea. The first ones win where they have data. The curve of the Earth and the refraction of the air
(0.87) are corrected. Needs numpy, scipy and rasterio, and opencv to draw.
"""

import argparse
import re

import numpy as np
from scipy.ndimage import map_coordinates


def check(dems, e, n):
    """stop if the height maps cannot answer for this place"""
    import rasterio

    systems, inside = set(), False
    for path in dems:
        with rasterio.open(path) as d:
            if d.crs is not None and not d.crs.is_projected:
                raise ValueError(f"{path} is in degrees: convert it to metres")
            if d.crs is None:
                print(f"WARNING: {path} does not say its system: it must be the one of E N")
            else:  # only the part of the map, without the one of the heights
                systems.add(re.search(r'PROJC(?:S|RS)\["([^"]+)"', d.crs.to_wkt()).group(1))
            inside |= d.bounds.left <= e <= d.bounds.right and d.bounds.bottom <= n <= d.bounds.top
    if len(systems) > 1:
        raise ValueError(f"the height maps use different systems: {sorted(systems)}")
    if not inside:
        raise ValueError("there is no height at E N: is it E first, and in the system of the map?")
    if np.isnan(ground(dems, np.array([[float(e)]]), np.array([[float(n)]]))).any():
        print("WARNING: the map has no data at E N. That is normal in the sea")


def ground(dems, x, y):
    import rasterio

    z = np.full(x.shape, np.nan)
    for path in reversed(dems):
        with rasterio.open(path) as d:
            a, t, nodata = d.read(1).astype(float), d.transform, d.nodata
        if nodata is not None:
            a[a == nodata] = np.nan
        q = map_coordinates(
            a,
            [(t[5] - y) / -t[4] - 0.5, (x - t[2]) / t[0] - 0.5],
            order=1,
            mode="constant",
            cval=np.nan,
        )
        z = np.where(np.isnan(q), z, q)
    return z


def skyline(dems, e, n, azimuths, height, near=60, far=32000):
    """distances, and the angle of the ground at each azimuth and distance"""
    r = np.concatenate([np.arange(near, 5000, 10), np.arange(5000, far, 25)])
    a, d = np.meshgrid(np.radians(azimuths), r, indexing="ij")
    z = ground(dems, e + d * np.sin(a), n + d * np.cos(a))
    ang = np.degrees(np.arctan2(z - height - d**2 * 0.87 / (2 * 6371000), d))
    return r, np.where(np.isnan(ang), -90, ang)


def draw(dems, e, n, height, out):
    import cv2

    r, ang = skyline(dems, e, n, np.arange(0, 360, 0.1), height)
    im, top = np.full((420, 3600, 3), 235, np.uint8), np.full(3600, -90.0)
    for j in range(len(r)):  # near hills dark, far hills light
        new = np.maximum(top, ang[:, j])
        for i in np.where(new > top + 1e-6)[0]:
            hi, lo = int(180 - new[i] * 36), int(min(419, 180 - top[i] * 36))
            if hi < 420:
                im[max(0, hi) : lo + 1, i] = int(40 + 170 * min(1, np.log(r[j] / 60) / np.log(500)))
        top = new
    for k in range(0, 3600, 150):
        cv2.putText(im, str(k // 10), (k, 20), 0, 0.6, (0, 0, 200), 2)
        cv2.line(im, (k, 24), (k, 40), (0, 0, 200), 2)
    cv2.imwrite(out, np.vstack([im[:, :1800], im[:, 1800:]]))


def solve(dems, e, n, height, size, hills):
    from scipy.optimize import least_squares

    c, r, az = np.array(hills, float).T
    az = az[0] + (az - az[0] + 180) % 360 - 180  # 346 and 12 are 26 degrees apart
    if len(set(np.round(az, 1))) < 3:
        raise ValueError("solve needs three or more different tops")
    w, h = size
    top = [skyline(dems, e, n, a + np.arange(-0.3, 0.31, 0.1), height)[1] for a in az]
    if min(t.max() for t in top) <= -90:
        raise ValueError("the height maps have no data towards one of the hills")
    dist = []
    for t in top:
        dist.append(np.unravel_index(t.argmax(), t.shape)[1])
    d = skyline(dems, e, n, [0.0], height)[0][dist]
    up = np.radians([t.max() for t in top])
    z = height + np.tan(up) * d  # apparent height of each top; its distance stays fixed

    def pixels(k, only_depth=False):
        yaw, tilt, fov, cam = np.radians(k[0]), np.radians(k[1]), np.radians(k[2]), k[3]
        el, da = np.arctan2(z - cam, d), np.radians(az) - yaw
        x, y, q = np.cos(el) * np.sin(da), np.cos(el) * np.cos(da), np.sin(el)
        f = w / 2 / np.tan(fov / 2)
        depth = y * np.cos(tilt) + q * np.sin(tilt)
        if only_depth:
            return depth
        v = q * np.cos(tilt) - y * np.sin(tilt)
        return np.r_[w / 2 + f * x / depth - c, h / 2 - f * v / depth - r]

    mid = np.interp(w / 2, np.sort(c), az[np.argsort(c)])
    tries = [
        least_squares(pixels, [mid, 0, fov, height], x_scale=[1, 1, 5, 20])
        for fov in (10, 30, 60, 85)
    ]
    ahead = [q for q in tries if (pixels(q.x, only_depth=True) > 0).all()]
    if not ahead:
        raise ValueError("no camera sees all those tops: check the columns, rows and azimuths")
    s = min(ahead, key=lambda q: q.cost)
    free = max(1, 2 * len(az) - 4)
    err = np.sqrt(np.diag(np.linalg.pinv(s.jac.T @ s.jac)) * max(2 * s.cost / free, 0.25))
    found = np.r_[s.x[0] % 360, s.x[1:]]
    return found, err, pixels(s.x).reshape(2, -1).T, d


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("what", choices=["draw", "angle", "solve"])
    p.add_argument("--dem", nargs="+", required=True)
    p.add_argument("--at", nargs=2, type=float, required=True, metavar=("E", "N"))
    p.add_argument(
        "--height", nargs="+", type=float, required=True, help="height of the camera above the sea"
    )
    p.add_argument("--azimuth", nargs=2, type=float, default=(0, 360))
    p.add_argument("--out", default="hills.png")
    p.add_argument("--size", nargs=2, type=int, metavar=("WIDTH", "HEIGHT"))
    p.add_argument(
        "--hill", nargs=3, type=float, action="append", metavar=("COLUMN", "ROW", "AZIMUTH")
    )
    k = p.parse_args()
    try:
        check(k.dem, *k.at)
    except ValueError as error:
        p.error(str(error))
    if k.what == "draw":
        draw(k.dem, *k.at, k.height[0], k.out)
    elif k.what == "solve":
        if not k.size or len(k.hill or []) < 3:
            p.error("solve needs --size and three or more --hill")
        try:
            x, err, miss, d = solve(k.dem, *k.at, k.height[0], k.size, k.hill)
        except ValueError as error:
            p.error(str(error))
        for name, a, b, unit in zip(
            ("direction", "tilt", "width of view", "height"), x, err, ("deg", "deg", "deg", "m")
        ):
            print(f"{name:14s}{a:9.2f} +- {b:.2f} {unit}")
        for q, m, far in zip(k.hill, miss, d):
            print(f"hill at {q[2]:.1f} deg, {far / 1000:.1f} km: misses by {np.hypot(*m):.1f} px")
        # an azimuth read with one decimal is worth more pixels in a photo with zoom
        if np.hypot(*miss.T).max() > max(3, k.size[0] / 500) + 0.1 * k.size[0] / x[2]:
            print("WARNING: the tops miss too much. Look at the place and the azimuths")
        if d.min() > 6000:
            print("WARNING: no near hill, the height is a guess")
        if len(k.hill) == 3:
            print("WARNING: three hills leave little to check with; add another")
    else:
        az = np.arange(*k.azimuth, 0.1)
        for h in k.height:
            r, a = skyline(k.dem, *k.at, az, h)
            i = np.unravel_index(a.argmax(), a.shape)
            print(
                f"camera at {h:.0f} m: highest hill {a.max():.2f} deg "
                f"at azimuth {az[i[0]]:.1f}, {r[i[1]] / 1000:.1f} km away; "
                f"mean of the skyline {a.max(1).mean():.2f} deg"
            )

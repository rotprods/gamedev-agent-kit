#!/usr/bin/env python3
"""Pixels per degree, stereo depth and missed frames for a headset. Pure geometry, standard library only.
The headset widths and fields of view below are inputs to try, not specifications: type your own."""

import math

DEG = 180 / math.pi


def centre_ppd(width, hfov):  # flat (rectilinear) eye image: pixels per degree at the middle
    return (width / 2) / math.tan(math.radians(hfov / 2)) / DEG


def column(
    x, z, eye_x, width, hfov
):  # pixel column of point (x, z) seen by an eye at eye_x looking along +z
    return width / 2 + (x - eye_x) / z * (width / 2) / math.tan(math.radians(hfov / 2))


print("## 1. pixels per degree of the eye image (the app's render target, before lens distortion)")
print("width hfov  width/hfov  centre  edge(10 deg inside)")
for w, f in ((1440, 90), (1832, 90), (2064, 90), (2064, 110), (3660, 100)):
    edge = math.radians(f / 2 - 10)
    k = (w / 2) / math.tan(math.radians(f / 2))
    print(
        f"{w:5} {f:4}  {w / f:10.1f}  {centre_ppd(w, f):6.1f}  {k / math.cos(edge) ** 2 / DEG:6.1f}"
    )

print("\n## 2. text: height of a letter in pixels (centre) and in mm, by visual angle")
for a in (0.35, 0.6, 1.0, 1.5):
    px = "  ".join(f"{w}/{f}: {a * centre_ppd(w, f):4.1f} px" for w, f in ((1440, 90), (2064, 90)))
    mm = "  ".join(
        f"{d} m: {2 * d * math.tan(math.radians(a / 2)) * 1000:4.1f} mm" for d in (0.5, 1, 2)
    )
    print(f"{a:4} deg  {px}  | {mm}")

IPD, W, F = 0.063, 2064, 90
ppd = centre_ppd(W, F)


def stereo_px(
    d, t
):  # difference between the two eyes of the offset of a point at d+t behind a point at d
    a = column(0, d, -IPD / 2, W, F) - column(0, d, IPD / 2, W, F)
    b = column(0, d + t, -IPD / 2, W, F) - column(0, d + t, IPD / 2, W, F)
    return a - b


def formula(d, t, base):
    return base * t / (d * (d + t)) * DEG * ppd


def distance(t, base, px):  # solves base*t/(d(d+t)) = px in radians, for d
    r = px / ppd / DEG
    return (-t + math.sqrt(t * t + 4 * base * t / r)) / 2


print(
    f"\n## 3. flat impostor: eye image {W} px / {F} deg, eyes {IPD * 1000:.0f} mm apart, {ppd:.1f} px per degree"
)
print(
    "check, projection against formula (px):",
    [(d, round(stereo_px(d, 0.5), 3), round(formula(d, 0.5, IPD), 3)) for d in (1, 5, 20)],
)
print("depth of object | distance from which the depth is under 1 px / 0.5 px")
print("                | between the eyes      | head moved 10 cm       | head moved 30 cm")
for t in (0.1, 0.5, 2.0, 5.0):
    cells = [
        f"{distance(t, b, 1):5.1f} m / {distance(t, b, 0.5):5.1f} m" for b in (IPD, 0.10, 0.30)
    ]
    print(f"{t:5.1f} m          | " + " | ".join(cells))

print("\n## 4. one missed frame: the old image is shown again")
print(
    "Hz  period_ms  head 60 deg/s  200 deg/s   object 1 m/s at 2 m (rotation-only reprojection leaves this)"
)
for hz in (72, 90, 120):
    p = 1 / hz
    print(
        f"{hz:3}  {p * 1000:8.2f}  {60 * p:8.2f} deg  {200 * p:6.2f} deg   {math.atan(p / 2) * DEG:.2f} deg = "
        f"{math.atan(p / 2) * DEG * ppd:.1f} px"
    )
print(f"a head turning 200 deg/s at 90 Hz without reprojection is off by {200 / 90 * ppd:.0f} px")

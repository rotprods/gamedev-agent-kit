#!/usr/bin/env python3
"""Rock from photos: arches, caves, pillars and cliffs, for any place and any number of photos.

Needs numpy, scipy and scikit-image. No Blender.

Camera: dict(q=(x, y, z, heading, pitch, roll, focal), w=width, h=height). Metres and radians;
heading 0 is north and grows to the east; focal in image widths (about 0.7 for a phone).
from_photo_camera and to_photo_camera change it from and to the JSON of photo_camera.py.
Outline: a list of pixels [(u, v), ...] of that photo. A shape is a function f(X, Y, Z) ->
distance in metres, negative inside the rock.

  python3 rock_from_photos.py test [OUT.png]

The test rebuilds an invented arch from three simulated photos and checks it.
"""

# X, Y, Z, U, V, P, T: the usual letters for coordinates, points and triangles.
# ruff: noqa: N803, N806, N814, E731, E741

import sys

import numpy as np
from scipy.optimize import least_squares


# ---- camera
def axes(q):
    y, p, a = q[3:6]
    d = np.array([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)])
    r = np.array([np.cos(y), -np.sin(y), 0.0])
    u = np.cross(r, d)
    return d, r * np.cos(a) + u * np.sin(a), u * np.cos(a) - r * np.sin(a)


def project(c, X, Y, Z):
    """pixel (u, v) and distance in front of the camera"""
    d, r, u = axes(c["q"])
    x, y, z = X - c["q"][0], Y - c["q"][1], Z - c["q"][2]
    f = c["q"][6] * c["w"]
    t = x * d[0] + y * d[1] + z * d[2]
    s = np.where(np.abs(t) < 1e-3, 1e-3, t)
    return (
        c["w"] / 2 + f * (x * r[0] + y * r[1] + z * r[2]) / s,
        c["h"] / 2 - f * (x * u[0] + y * u[1] + z * u[2]) / s,
        t,
    )


def _radians(c):
    y, p, a = c["q"][3:6]
    if abs(y) > 6.3 or abs(p) > 1.6 or abs(a) > 3.2:
        raise ValueError(f"the angles of a camera go in radians, and these are {y}, {p}, {a}")


def from_photo_camera(k):
    """camera of this script from one of photo_camera.py. That one can have its centre moved,
    in a photo that was cut, and this one cannot
    """
    w, h = k["size"]
    u, v = k.get("centre", (w / 2, h / 2))
    if np.hypot(u - w / 2, v - h / 2) > 0.01 * w:
        raise ValueError(
            "the photo was cut: use the whole photo, or solve it again without cutting"
        )
    a = np.radians([(k["azimuth"] + 180) % 360 - 180, k["pitch"], k["roll"]])
    focal = 0.5 / np.tan(np.radians(k["hfov"]) / 2)
    return dict(q=(*k["position"], *a.tolist(), float(focal)), w=w, h=h)


def to_photo_camera(c):
    """the way back: save {name: camera} as JSON, and "photo_camera.py add" puts it in Blender"""
    _radians(c)
    q = [float(v) for v in c["q"]]
    y, p, a = np.degrees(q[3:6]).tolist()
    return dict(
        size=[c["w"], c["h"]],
        position=q[:3],
        azimuth=y % 360,
        pitch=p,
        roll=a,
        hfov=float(2 * np.degrees(np.arctan(0.5 / q[6]))),
        centre=[c["w"] / 2, c["h"] / 2],
    )


def rays(c, width=240):
    """origin and directions of a small picture of that photo"""
    _radians(c)
    d, r, u = axes(c["q"])
    k = c["w"] / width
    n = round(c["h"] / k)
    U, V = np.meshgrid((np.arange(width) + 0.5) * k, (np.arange(n) + 0.5) * k)
    f = c["q"][6] * c["w"]
    D = d + ((U - c["w"] / 2) / f)[..., None] * r - ((V - c["h"] / 2) / f)[..., None] * u
    return np.array(c["q"][:3], float), D / np.linalg.norm(D, axis=-1, keepdims=True)


def solve(cameras, points, pixels, sigma_px=0.01, sigma_pos=5.0, sigma_focal=0.05):
    """fits all the photos at once. points = {name: (x, y, z, error in m)}; pixels = {photo:
    {name: (u, v)}}. cameras = first guess; take the focal from the EXIF, with sigma_focal=.01,
    and add two far points: without focal and far points, with the same error in pixels, the
    simulated camera was 1.4 m from its place; with both, 0.3. Returns cameras, points and the
    error of each pixel in % of the width (more than 2: a badly identified point). A photo needs
    four points or more, and six to have something to check with
    """
    for k, c in cameras.items():
        _radians(c)
        if len(pixels.get(k, {})) < 4:
            raise ValueError(f"{k} needs four points or more: with fewer, a wrong camera also fits")
    K, N = list(cameras), list(points)
    q0 = np.concatenate(
        [np.array(cameras[k]["q"], float) for k in K] + [np.array(points[n][:3], float) for n in N]
    )
    e = np.array([points[n][3] for n in N])
    sq = np.array([sigma_pos] * 3 + [0.5, 0.3, 0.05, sigma_focal])

    def split(x):
        return {k: dict(cameras[k], q=x[7 * i : 7 * i + 7]) for i, k in enumerate(K)}, {
            n: x[7 * len(K) + 3 * i : 7 * len(K) + 3 * i + 3] for i, n in enumerate(N)
        }

    def pix(x):
        C, P = split(x)
        return [
            (k, n, (np.array(project(C[k], *P[n])[:2]) - pixels[k][n]) / C[k]["w"])
            for k in K
            for n in pixels[k]
        ]

    def res(x):
        return np.concatenate(
            [d / sigma_px for *_, d in pix(x)]
            + [
                (x[: 7 * len(K)] - q0[: 7 * len(K)]) / np.tile(sq, len(K)),
                (x[7 * len(K) :] - q0[7 * len(K) :]) / np.repeat(e, 3),
            ]
        )

    s = least_squares(
        res, q0, loss="soft_l1", x_scale=np.concatenate([np.tile(sq, len(K)), np.repeat(e, 3)])
    ).x
    for i in range(len(K)):
        s[7 * i + 3] = (s[7 * i + 3] + np.pi) % (2 * np.pi) - np.pi
    C, P = split(s)
    return C, P, {(k, n): round(100 * float(np.hypot(*d)), 2) for k, n, d in pix(s)}


def _line(c, u, v):
    _radians(c)
    d, r, h = axes(c["q"])
    f = c["q"][6] * c["w"]
    w = d + (u - c["w"] / 2) / f * r - (v - c["h"] / 2) / f * h
    return np.array(c["q"][:3], float), w / np.linalg.norm(w)


def on_ground(c, u, v, z=0.0):
    """point (x, y, z) where the line of a pixel meets that height. With a low camera a rounded
    foot moves it by metres: use triangulate
    """
    o, w = _line(c, u, v)
    t = (z - o[2]) / w[2] if w[2] else -1
    if t <= 0:
        raise ValueError(f"the line of the pixel {u:.0f}, {v:.0f} does not meet the height {z}")
    return o + w * t


def triangulate(views):
    """the same point in two photos or more: [(camera, (u, v)), ...]. Returns the point and how
    far the lines are from it, in metres. That distance says nothing about the depth when the
    photos are from almost the same place, so those are refused
    """
    if len(views) < 2:
        raise ValueError("triangulate needs the point in two photos or more")
    ways = np.array([_line(c, *p)[1] for c, p in views])
    between = np.degrees(np.arccos(np.clip(ways @ ways.T, -1, 1)))
    if between.max() < 2:
        raise ValueError("the photos are from almost the same place: they do not give the depth")
    if not ((between > 2) & (between < 178)).any():
        raise ValueError(
            "the photos and the point are on the same line: they do not give the depth"
        )
    a, b, lines = np.zeros((3, 3)), np.zeros(3), []
    for c, (u, v) in views:
        o, w = _line(c, u, v)
        m = np.eye(3) - np.outer(w, w)
        a += m
        b += m @ o
        lines.append((m, o))
    p = np.linalg.solve(a, b)
    return p, max(float(np.linalg.norm(m @ (p - o))) for m, o in lines)


# ---- pieces
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def polygon(U, V, P):
    """signed distance to a closed outline, in pixels: negative inside"""
    P = np.array(P, float)
    d = np.full(np.shape(U), 1e18)
    s = np.zeros(np.shape(U), bool)
    for (a, b), (c, e) in zip(P, np.roll(P, -1, 0)):
        w, z = c - a, e - b
        t = np.clip(((U - a) * w + (V - b) * z) / max(w * w + z * z, 1e-9), 0, 1)
        d = np.minimum(d, (U - a - t * w) ** 2 + (V - b - t * z) ** 2)
        if e != b:
            s ^= ((b > V) != (e > V)) & (U < w * (V - b) / (e - b) + a)
    return np.where(s, -1, 1) * np.sqrt(d)


_GRIDS = {}


def _grid(c, P, smooth):
    key = (c["w"], c["h"], smooth, tuple(map(tuple, np.round(P, 2))))
    m = 0.4 * c["w"]
    q = c["w"] / 600
    if key not in _GRIDS:
        from scipy.ndimage import gaussian_filter

        U, V = np.meshgrid(np.arange(-m, c["w"] + m, q), np.arange(-m, c["h"] + m, q))
        _GRIDS[key] = gaussian_filter(polygon(U, V, P), smooth / q)
    return _GRIDS[key], m, q


def cone(c, P, X, Y, Z, smooth=0.0):
    """an outline of the photo taken to the world: distance in metres, negative inside. smooth,
    in pixels, takes away the fan of lines that an outline with many points leaves (4 to 8 for a
    photo 1200 wide)
    """
    _radians(c)
    u, v, t = project(c, X, Y, Z)
    a = np.maximum(t, 0.3) / (c["q"][6] * c["w"])
    if smooth:
        from scipy.ndimage import map_coordinates

        g, m, q = _grid(c, P, smooth)
        U, V = np.clip(u, -m, c["w"] + m - 2 * q), np.clip(v, -m, c["h"] + m - 2 * q)
        d = map_coordinates(g, [(V + m) / q, (U + m) / q], order=1) + np.hypot(u - U, v - V)
    else:
        d = polygon(u, v, P)
    return np.where(t > 0.3, d * a, 0.6 - np.minimum(t, 0.3))


def _towards(c, heading=None):
    a = c["q"][3] if heading is None else heading
    if abs(a) > 6.3:
        raise ValueError(f"heading goes in radians, and this is {a}")
    return np.array([np.sin(a), np.cos(a)])


def cushion(X, Y, Z, centre, depth, views, edge=1.0, n=2.4, k=0.3, heading=None, smooth=0.0):
    """for a cliff or a block: the outline of each photo, rounded into the depth, and crossed.
    views = [(camera, outline)]; depth = half thickness (with one photo it is inferred); edge =
    metres that it takes to round from the border: a little more than depth for a hill or an
    arch, small for a flat wall; n = 2 egg, 4 wall. heading = the direction of the thickness.
    Without it, that of the first photo: put the most frontal one first
    """
    f = None
    e = _towards(views[0][0], heading)
    d = np.abs((X - centre[0]) * e[0] + (Y - centre[1]) * e[1]) / depth
    for c, P in views:
        t = np.maximum(cone(c, P, X, Y, Z, smooth) / edge + 1, 0)
        g = ((t**n + d**n) ** (1 / n) - 1) * min(edge, depth)
        f = g if f is None else smax(f, g, k)
    return f


def lathe(X, Y, Z, centre, views, flat=None, n=2.2, k=0.25, rows=80):
    """for a pillar or a mushroom rock: at each height, an oval between the left and the right
    edge. flat = depth / width: 0.8 with one photo; 1 with several, because the depth of one cuts
    the width of another. centre = (x, y), or [(z, x, y), ...] if it leans or the cap hangs to
    one side. An outline that is not closed is closed with a straight line: draw it to the ground
    """
    from scipy.ndimage import gaussian_filter1d

    f = None
    flat = flat or (0.8 if len(views) == 1 else 1.0)
    if np.ndim(centre) == 2:
        q = np.array(sorted(centre), float)
        centre = np.interp(Z, q[:, 0], q[:, 1]), np.interp(Z, q[:, 0], q[:, 2])
    for c, P in views:
        _radians(c)
        P = np.array(P, float)
        A = np.r_[P, P[:1]]
        vs = np.linspace(P[:, 1].min() + 0.5, P[:, 1].max() - 0.5, rows)
        I, D = [], []
        for y in vs:
            j = np.flatnonzero((A[:-1, 1] - y) * (A[1:, 1] - y) <= 0)
            h = A[j + 1, 1] - A[j, 1]
            x = A[j, 0] + (y - A[j, 1]) / np.where(h == 0, 1, h) * (A[j + 1, 0] - A[j, 0])
            I.append(x.min())
            D.append(x.max())
        u, v, t = project(c, X, Y, Z)
        m = np.maximum(t, 0.3) / (c["q"][6] * c["w"])
        I, D = gaussian_filter1d(I, 1.0, mode="nearest"), gaussian_filter1d(D, 1.0, mode="nearest")
        a = np.maximum(np.interp(v, vs, (D - I) / 2), 2) * m
        e = _towards(c)
        d = np.abs((X - centre[0]) * e[0] + (Y - centre[1]) * e[1])
        g = (
            (
                ((np.abs(u - np.interp(v, vs, (I + D) / 2)) * m / a) ** n + (d / (a * flat)) ** n)
                ** (1 / n)
                - 1
            )
            * a
            * flat
        )
        g = smax(g, np.maximum(vs[0] - v, v - vs[-1]) * m, 0.05)
        f = g if f is None else smax(f, g, k)
    return f


def through_hole(X, Y, Z, centre, depth, views, opens=0.25, k=0.4, heading=None, smooth=0.0):
    """arch or window: what must be removed (negative = air). If one photo sees through a pixel,
    there is no rock on that whole line: so the cones of the photos are ADDED, not crossed.
    Outline = what you see THROUGH it, sky and ground of the other side, without the inner wall.
    With the sky only, a step of rock stays in the way and the score does not see it. opens = how
    much it widens for each metre away from the centre; depth = a little more than half the
    thickness
    """
    f = None
    e = _towards(views[0][0], heading)
    d = np.abs((X - centre[0]) * e[0] + (Y - centre[1]) * e[1])
    for c, P in views:
        g = np.maximum(
            cone(c, P, X, Y, Z, smooth) - opens * np.maximum(d - 0.3 * depth, 0), d - depth
        )
        f = g if f is None else smin(f, g, k)
    return f


def cave(centre, points, smooth=3e-3):
    """cave: distance from a point inside, interpolated from points (x, y, z) of the wall read in
    the photos. Returns f (negative = air)
    """
    from scipy.interpolate import RBFInterpolator as RBF
    from scipy.ndimage import map_coordinates as mc

    c = np.array(centre, float)
    q = np.array(points, float) - c
    n = np.linalg.norm(q, axis=1)
    r = RBF(q / n[:, None], np.log(n), kernel="thin_plate_spline", smoothing=smooth)
    a, e = np.meshgrid(
        np.radians(np.arange(-180, 181, 3.0)), np.radians(np.arange(-90, 91, 3.0)), indexing="ij"
    )
    T = np.clip(
        np.exp(
            r(
                np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], -1).reshape(
                    -1, 3
                )
            )
        ),
        n.min() * 0.5,
        n.max() * 1.5,
    ).reshape(a.shape)
    T[-1] = T[0]

    def f(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        m = np.sqrt(x * x + y * y + z * z) + 1e-6
        R = mc(
            T,
            [
                np.degrees(np.arctan2(y, x)) / 3 + 60,
                np.degrees(np.arcsin(np.clip(z / m, -1, 1))) / 3 + 30,
            ],
            order=1,
            mode="nearest",
        )
        return (m - R) * 0.72

    return f


def mouth(X, Y, Z, camera, outline, throat, opens=0.8, limit=3.0):
    """mouth of a cave (negative = air): the outline of the photo holds at the throat (x, y), and
    from there it opens towards the camera. Without opening, that camera sees a wall with a hole
    """
    e = _towards(camera)
    d = (throat[0] - X) * e[0] + (throat[1] - Y) * e[1]
    return cone(camera, outline, X, Y, Z) - np.clip(d * opens, 0, limit)


def remove(rock, air, k=0.3):
    """big k = blunt lip (cave, 2-3); small k = thin edge (arch, 0.2)"""
    return smax(rock, -air, k)


# ---- judge of the shape, without a mesh
def grey(f, camera, width=240, far=200.0, steps=500, careful=0.6, water=None):
    """grey picture and mask of the sky. water = height of the sea: without it the sea counts as
    sky. far: must reach the last hill; on flat ground the horizon is drawn at that distance. f
    includes the ground
    """
    o, D = rays(camera, width)
    s = D.shape[:2]
    D = D.reshape(-1, 3)
    g = (lambda X, Y, Z: np.minimum(f(X, Y, Z), Z - water)) if water is not None else f
    t = np.full(len(D), 0.3)
    alive = np.ones(len(D), bool)
    hit = ~alive
    for _ in range(steps):
        i = np.flatnonzero(alive)
        if not len(i):
            break
        d = g(*(o + D[i] * t[i, None]).T)
        c = d < 0.002 * t[i]
        hit[i[c]] = True
        alive[i[c]] = False
        t[i[~c]] += np.maximum(d[~c] * careful, 0.02)
        alive[i] &= t[i] < far
    if alive.mean() > 0.002:
        print(
            f"WARNING: {alive.mean():.1%} of the rays do not end and count as rock; use more steps"
        )
    hit |= alive
    P = o + D * t[:, None]
    N = np.stack([g(*(P + q).T) - g(*(P - q).T) for q in np.eye(3) * 0.04], 1)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    L = 0.25 + 0.75 * np.clip(N @ np.array([0.4, -0.45, 0.8]), 0, 1)
    return np.where(hit, L, 0).reshape(s), ~hit.reshape(s)


def likeness(sky, camera, areas):
    """areas = {name: [outlines of sky in the photo]}. Keep the hole of an arch apart: with much
    sky around, a closed arch also passes. Give all the sky of the photo: a piece of sky of the
    model that is in no outline is rock that is missing, and it counts against every area.
    Returns 0 to 1 for each area, or None if the photo has no sky there. An opening less than 15
    pixels wide gives no useful score. In both cases use the lines and your eyes
    """
    h, w = sky.shape
    k = camera["w"] / w
    U, V = np.meshgrid((np.arange(w) + 0.5) * k, (np.arange(h) + 0.5) * k)
    R = {
        n: np.any([polygon(U, V, P) < 0 for P in L], 0) if L else np.zeros((h, w), bool)
        for n, L in areas.items()
    }
    from scipy.ndimage import binary_opening, distance_transform_edt

    sal = dict.fromkeys(R)
    there = [n for n in R if R[n].any()]
    if there:
        # the opening leaves out the thin line between two outlines that almost agree
        gone = binary_opening(sky & ~np.any(list(R.values()), 0), iterations=2)
        nearest = np.argmin([distance_transform_edt(~R[n]) for n in there], 0)
        for i, n in enumerate(there):
            a = sky & (nearest == i) | gone
            sal[n] = round(float((a & R[n]).sum() / (a | R[n]).sum()), 3)
    return sal


def outlines(mask, camera, tolerance=0.7):
    """outlines of a mask (from a threshold of the photo, for example), in pixels of the photo,
    the longest first
    """
    from skimage.measure import approximate_polygon, find_contours

    k = camera["w"] / mask.shape[1]
    found = sorted(find_contours(np.pad(mask, 1).astype(float), 0.5), key=len, reverse=True)
    return [
        [((x - 0.5) * k, (y - 0.5) * k) for y, x in approximate_polygon(p, tolerance)[:-1]]
        for p in found
    ]


def side_by_side(photo, g, out):
    """photo on the left and grey model on the right, to open it"""
    from skimage.io import imread, imsave
    from skimage.transform import resize

    f = imread(photo)
    f = f[..., :3] if f.ndim == 3 else np.repeat(f[..., None], 3, 2)
    imsave(
        out,
        (np.hstack([resize(f, (*g.shape, 3)), np.repeat(g[..., None], 3, 2)]) * 255).astype("u1"),
    )


# ---- mesh
def mesh(f, box, voxel, block=40):
    """box = (x0, y0, z0, x1, y1, z1). Works in blocks and skips those without surface. Try with
    0.16 and end with 0.08
    """
    from skimage.measure import marching_cubes

    c = np.array(box, float)
    n = np.ceil((c[3:] - c[:3]) / voxel).astype(int) + 1
    E = [c[i] + np.arange(n[i]) * voxel for i in range(3)]
    V = np.empty(n, "f4")
    for i in range(0, n[0], block):
        for j in range(0, n[1], block):
            for k in range(0, n[2], block):
                a, b, d = E[0][i : i + block], E[1][j : j + block], E[2][k : k + block]
                m = [q[[0, len(q) // 2, -1]] for q in (a, b, d)]
                g = f(*np.meshgrid(*m, indexing="ij"))
                r = np.linalg.norm([q[-1] - q[0] for q in (a, b, d)]) / 2
                V[i : i + block, j : j + block, k : k + block] = (
                    g[1, 1, 1]
                    if np.abs(g).min() > 1.6 * r + voxel
                    else f(*np.meshgrid(a, b, d, indexing="ij"))
                )
    v, t, _, _ = marching_cubes(V, 0.0, spacing=(voxel,) * 3)
    return (v + c[:3]).astype("f4"), t.astype("i4")


def check_mesh(V, T, box=None, f=None):
    """open edges (those of one face) and loose pieces, with their number of triangles. With box,
    how many open edges are not at its border (must be 0). With f, the part of the surface that
    has rock inside and air outside (must be near 1)
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1).astype("i8")
    _, i, n = np.unique(E[:, 0] * len(V) + E[:, 1], return_index=True, return_counts=True)
    _, l = connected_components(
        coo_matrix((np.ones(len(E), "i1"), (E[:, 0], E[:, 1])), (len(V),) * 2), directed=False
    )
    A = E[i[n == 1]]
    r = dict(
        open=len(A),
        pieces=sorted(
            np.bincount(np.unique(l[T[:, 0]], return_inverse=True)[1]).tolist(), reverse=True
        ),
    )
    m = float(np.median(np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)))
    if box is not None:
        c = np.array(box)
        r["open_inside"] = int(
            (~((V[A] < c[:3] + 1.5 * m) | (V[A] > c[3:] - 1.5 * m)).any(2)).any(1).sum()
        )
    if f is not None:
        a, b, c = V[T].transpose(1, 0, 2)
        N = np.cross(b - a, c - a)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        M = (a + b + c) / 3
        r["sign"] = round(float(((f(*(M - N * m).T) < 0) & (f(*(M + N * m).T) > 0)).mean()), 3)
    return r


# ---- test: a known arch, three simulated photos, and it is rebuilt from their outlines only
def _truth(X, Y, Z, ground=True):
    m = (np.sqrt((X / 6) ** 2 + (Y / 2.2) ** 2 + ((Z - 1) / 7) ** 2) - 1) * 2.2
    h = (np.sqrt(((X - 0.6) / 2.4) ** 2 + ((Z - 1.5) / 3.2) ** 2) - 1) * 2.4
    m = smax(m, -h, 0.3)
    return smin(m, Z, 0.3) if ground else m


def _outlines(sky, c):
    """(outline of the mass, hole, sky outside) of a simulated picture; in a real photo you draw
    them by hand
    """
    from scipy.ndimage import label

    l, _ = label(sky)
    o = np.argsort(-np.bincount(l.ravel())[1:]) + 1
    return outlines(l != o[0], c)[0], outlines(l == o[1], c)[0], outlines(l == o[0], c)[0]


def self_test(out=None):
    C = {
        "front": dict(q=(1.0, -22.0, 1.6, -0.03, 0.10, 0.02, 0.9), w=1200, h=900),
        "left": dict(q=(-9.0, -19.0, 1.7, 0.44, 0.11, 0.0, 0.9), w=1200, h=900),
        "right": dict(q=(8.0, -18.0, 1.6, -0.40, 0.12, -0.01, 0.85), w=1200, h=900),
    }
    # 1. cameras: spoil them and find them again
    rng = np.random.default_rng(4)
    Q = {f"p{i}": rng.uniform((-6, -2, 0), (6, 2, 8)) for i in range(12)}
    Q.update(l0=np.array([-25.0, 60, 12]), l1=np.array([20.0, 75, 15]))
    px = {
        k: {n: tuple(np.array(project(c, *p)[:2]) + rng.normal(0, 2, 2)) for n, p in Q.items()}
        for k, c in C.items()
    }
    wrong = {
        k: dict(c, q=tuple(np.array(c["q"]) + [2, -2, 0.4, 0.08, -0.05, 0.02, 0.01]))
        for k, c in C.items()
    }
    C2, _, err = solve(wrong, {n: (*p, 0.05) for n, p in Q.items()}, px, sigma_focal=0.01)
    distance = max(np.linalg.norm(np.array(C2[k]["q"][:3]) - C[k]["q"][:3]) for k in C)
    mean = np.mean(list(err.values()))
    print(f"cameras: mean error {mean:.2f} % of the width; the worst is {distance:.2f} m")
    print("from its place (it started at 2.9)")
    good = [distance < 0.8, mean < 0.5]
    # 2. shape: from the outlines only
    F = {k: grey(_truth, c, far=80) for k, c in C.items()}
    K = {k: _outlines(F[k][1], C[k]) for k in C}
    ways = {
        k: _outlines(grey(lambda X, Y, Z: _truth(X, Y, Z, False), c, far=80)[1], c)[1]
        for k, c in C.items()
    }
    mass = lambda X, Y, Z: cushion(
        X, Y, Z, (0, 0), 2.2, [(C[k], K[k][0]) for k in C], 1.6, 2.2, 0.1
    )
    air = lambda X, Y, Z: through_hole(X, Y, Z, (0, 0), 3.0, [(C[k], ways[k]) for k in C], 0.0)
    rebuilt = lambda X, Y, Z: smin(remove(mass(X, Y, Z), air(X, Y, Z), 0.05), Z, 0.1)
    closed = lambda X, Y, Z: smin(mass(X, Y, Z), Z, 0.1)
    par = []
    for k, c in C.items():
        z = dict(sky=[K[k][2]], hole=[K[k][1]])
        g, s = grey(rebuilt, c, far=80)
        a = likeness(s, c, z)
        b = likeness(grey(closed, c, far=80)[1], c, z)
        par.append(np.hstack([F[k][0], g]))
        print(k, "likeness", a, "| with the arch closed", b)
        good += [a["sky"] > 0.8, a["hole"] > 0.75, b["hole"] < 0.1]
    en = rebuilt(*np.array([[0.6, 0, 0.8], [0.6, 0, 0.5]]).T)
    print("free way at ground level:", bool((en > 0.3).all()))
    good += [(en > 0.3).all()]
    # 3. mesh
    B = (-8, -4, -1, 8, 4, 10)
    V, T = mesh(rebuilt, B, 0.16)
    r = check_mesh(V, T, B, rebuilt)
    print("mesh:", len(T), "triangles,", r)
    hollow = check_mesh(V, T, B, lambda *q: np.maximum(rebuilt(*q), 0))
    torn = check_mesh(V, np.delete(T, len(T) // 2, 0), B)
    good += [
        len(r["pieces"]) == 1,
        r["open_inside"] == 0,
        r["sign"] > 0.97,
        hollow["sign"] < 0.1,
        torn["open_inside"] > 0,
    ]
    p, _ = triangulate([(c, np.array(project(c, 1.0, 0.5, 3.0)[:2])) for c in C.values()])
    c = C["front"]
    good += [
        np.abs(p - [1, 0.5, 3]).max() < 1e-6,
        np.abs(on_ground(c, *project(c, 2.0, -3.0, 0.0)[:2]) - [2, -3, 0]).max() < 1e-6,
    ]
    if out:
        from skimage.io import imsave

        imsave(out, (np.vstack(par) * 255).astype("u1"))
    good = [bool(b) for b in good]
    print("PASS" if all(good) else "FAIL", good)
    return 0 if all(good) else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["test"]:
        sys.exit(self_test(sys.argv[2] if len(sys.argv) > 2 else None))
    print(__doc__)
    sys.exit(0 if sys.argv[1:] in ([], ["-h"], ["--help"]) else 2)

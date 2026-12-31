"""WCAG 2.2 general flash checker on generated frames (grey levels as relative luminance)."""

import numpy as np


def flashes_per_second(L, fps):
    """L: (frames, pixels) relative luminance. Per pixel: max flashes in any 1 s window.
    A transition is a move of >= 0.1 from the last turning point, with the darker end < 0.8."""
    n, p = L.shape
    lo, hi = L[0].copy(), L[0].copy()
    d = np.zeros(p, int)  # direction of last counted transition
    T = np.zeros((n, p), int)
    for i in range(1, n):
        x = L[i]
        up = (x - lo >= 0.1) & (lo < 0.8) & (d != 1)
        dn = (hi - x >= 0.1) & (x < 0.8) & (d != -1)
        T[i] = up | dn
        d = np.where(up, 1, np.where(dn, -1, d))
        lo = np.where(up | dn, x, np.minimum(lo, x))
        hi = np.where(up | dn, x, np.maximum(hi, x))
        lo = np.where((d == 1) & ~up, x, lo)  # after a rise only a new peak matters
        hi = np.where((d == -1) & ~dn, x, hi)
    w = int(round(fps))
    c = np.vstack([np.zeros((1, p), int), np.cumsum(T, 0)])
    return (c[min(w, n) :] - c[: n + 1 - min(w, n)]).max(0) // 2


def naive(L, fps):
    """common shortcut: compare each frame only with the previous one."""
    d = np.diff(L[:, 0])
    big = np.where((np.abs(d) >= 0.1) & (np.minimum(L[1:, 0], L[:-1, 0]) < 0.8))[0]
    signs = []
    for i in big:
        if not signs or signs[-1][1] != np.sign(d[i]):
            signs.append((i, np.sign(d[i])))
    t = np.array([i for i, _ in signs])
    return max([((t >= a) & (t < a + fps)).sum() for a in t] or [0]) // 2


def square(f, fps, secs=3, lo=0.0, hi=0.5):
    t = (np.arange(int(secs * fps)) + 0.5) / fps
    return np.where((t * f) % 1 < 0.5, hi, lo)[:, None]


def fade(f, fps, secs=3):  # triangle wave 0..0.5
    t = np.arange(int(secs * fps)) / fps
    return (0.5 * (1 - np.abs((t * f) % 1 * 2 - 1)))[:, None]


def show(name, L, fps):
    a, b = int(flashes_per_second(L, fps).max()), int(naive(L, fps))
    print(
        f"{name:44s} reference {a:2d} {'FAIL' if a > 3 else 'pass'}   frame-to-frame {b:2d} {'FAIL' if b > 3 else 'pass'}"
    )


for f in (2, 3, 4, 5):
    show(f"square {f} Hz at 60 fps", square(f, 60), 60)
show("square 5 Hz, step 0.09", square(5, 60, hi=0.09), 60)
show("square 5 Hz, 0.85<->1.0 (both >= 0.8)", square(5, 60, lo=0.85, hi=1.0), 60)
show("smooth triangle 5 Hz at 60 fps", fade(5, 60), 60)
show("smooth triangle 5 Hz at 240 fps", fade(5, 240), 240)
print("capture rate, flicker drawn at 60 fps:")
s30 = square(30, 60)  # changes every frame
for label, step in (
    ("all 60 fps", 1),
    ("every 2nd frame (30 fps)", 2),
    ("every 3rd frame (20 fps)", 3),
    ("every 4th (15 fps)", 4),
):
    show(f"  30 Hz, {label}", s30[::step], 60 // step)

# area: 25 % of a 341x256 window at 1024x768; flashing square elsewhere black
limit = 341 * 256 // 4


def max_in_window(mask, wh=256, ww=341):
    c = np.pad(mask.astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return int((c[wh:, ww:] - c[:-wh, ww:] - c[wh:, :-ww] + c[:-wh, :-ww]).max())


print(f"area limit {limit} px (of a 341x256 window)")
for side in (140, 160, 250):
    m = np.zeros((768, 1024), bool)
    m[300 : 300 + side, 400 : 400 + side] = True
    w = max_in_window(m)
    print(
        f"  flashing square {side}px: {100 * m.mean():4.1f} % of the screen, {w} px in the worst window ->",
        "over" if w > limit else "under",
    )

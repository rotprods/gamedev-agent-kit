#!/usr/bin/env python3
"""Fewest pixels of letter height a template-matching reader needs, after two resamplings. Standard library only."""

import random

# 5x7 glyphs that are easy to mix up
ROWS = {
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "G": "01110 10001 10000 10111 10001 10001 01110",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
}
GLYPHS = {k: v.split() for k, v in ROWS.items()}


def ink(g, u, v):  # u, v in glyph cells
    return 1.0 if 0 <= u < 5 and 0 <= v < 7 and GLYPHS[g][int(v)][int(u)] == "1" else 0.0


def raster(g, height, dx, dy, samples):
    """Render a letter `height` pixels tall at a sub-pixel offset with samples x samples per pixel."""
    s, w, h = 7 / height, int(height * 5 / 7) + 3, height + 3
    return [
        [
            sum(
                ink(
                    g,
                    (x + (i + 0.5) / samples - 1 - dx) * s,
                    (y + (j + 0.5) / samples - 1 - dy) * s,
                )
                for i in range(samples)
                for j in range(samples)
            )
            / samples**2
            for x in range(w)
        ]
        for y in range(h)
    ]


def resample(
    img, fx, fy
):  # bilinear shift, like a second sampling of the eye image by the compositor
    h, w = len(img), len(img[0])

    def at(x, y):
        return img[min(y, h - 1)][min(x, w - 1)]

    return [
        [
            (at(x, y) * (1 - fx) + at(x + 1, y) * fx) * (1 - fy)
            + (at(x, y + 1) * (1 - fx) + at(x + 1, y + 1) * fx) * fy
            for x in range(w)
        ]
        for y in range(h)
    ]


def accuracy(height, samples, second, matched, trials, rng):
    """matched: the references went through the same sampling steps as the letters they are compared with."""
    step = 8 if matched else 4
    ref_samples = samples if matched else 4
    refs = []
    for g in GLYPHS:
        if matched and second:
            for i in range(4):
                for j in range(4):
                    img = raster(g, height, i / 4, j / 4, ref_samples)
                    refs += [(g, resample(img, a / 4, b / 4)) for a in range(4) for b in range(4)]
        else:
            refs += [
                (g, raster(g, height, i / step, j / step, ref_samples))
                for i in range(step)
                for j in range(step)
            ]
    good = 0
    for n in range(trials):
        g = list(GLYPHS)[n % len(GLYPHS)]
        img = raster(g, height, rng.random(), rng.random(), samples)
        if second:
            img = resample(img, rng.random(), rng.random())
        best, score = None, float("inf")
        for name, ref in refs:
            total = 0.0
            for ra, rb in zip(img, ref):
                total += sum((a - b) ** 2 for a, b in zip(ra, rb))
                if total >= score:
                    break
            else:
                best, score = name, total
        good += best == g
    return good / trials


TRIALS = 200
CASES = ((1, False), (4, False), (4, True))
print(f"share of letters read right (10 look-alike letters, {TRIALS} trials, chance 0.10)")
print(
    "A: references always 4x4 samples, never resampled.  B: references made the same way as the letters."
)
print("height_px | A 1 sample | A 4x4 | A 4x4+resample | B 1 sample | B 4x4 | B 4x4+resample")
for height in (4, 5, 6, 7, 8, 9, 10, 12):
    row = [
        accuracy(height, s, r, m, TRIALS, random.Random(height))
        for m in (False, True)
        for s, r in CASES
    ]
    print(f"{height:9} | " + " | ".join(f"{v:6.3f}" for v in row), flush=True)

"""Level during a crossfade: linear against equal-power, by how alike the two signals are."""

import numpy as np

SR = 48000
rng = np.random.default_rng(5)
n = 4 * SR  # a 4 s fade, so short windows hold many cycles
u = (np.arange(n) + 0.5) / n
LAWS = {"linear": (1 - u, u), "equal-power": (np.cos(u * np.pi / 2), np.sin(u * np.pi / 2))}


def rms(a):
    return np.sqrt(np.mean(a**2))


def level(a, b, law, win):
    """worst dip and worst bump (dB) against the average level of the two inputs."""
    ga, gb = LAWS[law]
    y = a * ga + b * gb
    ref = np.sqrt((rms(a) ** 2 + rms(b) ** 2) / 2)
    w = int(win * SR)
    v = [20 * np.log10(rms(y[i : i + w]) / ref + 1e-9) for i in range(0, n - w + 1, w // 2)]
    return min(v), max(v)


x, z = rng.standard_normal(n), rng.standard_normal(n)
pairs = {
    "same signal (r=1)": (x, x),
    "r=0.5": (x, 0.5 * x + np.sqrt(0.75) * z),
    "unrelated (r=0)": (x, z),
    "inverted (r=-1)": (x, -x),
}
print("noise pairs, 100 ms windows: dip / bump in dB")
for name, (a, b) in pairs.items():
    print(
        f"  {name:18s}"
        + "".join(
            f"  {law}: {level(a, b, law, 0.1)[0]:7.1f} / {level(a, b, law, 0.1)[1]:4.1f}"
            for law in LAWS
        )
    )
print("same test, other window (is the dip an effect of the window?) unrelated noise, linear:")
for win in (0.02, 0.4, 1.0):
    print(f"  {win * 1000:5.0f} ms window: dip {level(x, z, 'linear', win)[0]:5.1f} dB")

t = np.arange(n) / SR


def chord(freqs, ph):
    return sum(np.sin(2 * np.pi * f * t + p) for f, p in zip(freqs, ph))


C, F = (261.63, 329.63, 392.00), (349.23, 440.00, 523.25)
print("tonal pairs, 100 ms windows, 200 random start phases: range of the dip in dB")
for name, fa, fb in (("C chord -> F chord", C, F), ("C chord -> C chord, new take", C, C)):
    for law in LAWS:
        d = [
            level(chord(fa, rng.random(3) * 7), chord(fb, rng.random(3) * 7), law, 0.1)[0]
            for _ in range(200)
        ]
        print(
            f"  {name:30s} {law:12s} best {max(d):6.1f}  median {np.median(d):6.1f}  worst {min(d):6.1f}"
        )
print("unrelated layers at equal level: RMS above one layer (peaks not measured)")
for k in (2, 4, 8):
    s = sum(rng.standard_normal(n) for _ in range(k))
    print(
        f"  {k} layers: RMS +{20 * np.log10(rms(s)):.1f} dB (10*log10 k = {10 * np.log10(k):.1f})"
    )

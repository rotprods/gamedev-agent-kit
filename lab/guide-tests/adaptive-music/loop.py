"""Click at a loop point: size of the jump, and what a crossfade at the join does. 48 kHz."""

import numpy as np

SR, N = 48000, 48000
rng = np.random.default_rng(3)
t = np.arange(2 * N) / SR


def tone(f, ph=np.pi / 2):
    return 0.5 * np.sin(2 * np.pi * f * t + ph)  # starts on a crest


noise = 0.2 * rng.standard_normal(2 * N)


def joined(x, n, fade):
    """loop of n samples; its first `fade` samples blend from what followed the loop end (x[n:])."""
    y = x[:n].copy()
    if fade:
        g = np.linspace(0, 1, fade, endpoint=False)
        y[:fade] = x[n : n + fade] * (1 - g) + x[:fade] * g
    return y


def jump(y):  # step across the join / largest step inside the loop
    return abs(y[0] - y[-1]) / np.abs(np.diff(y)).max()


def click_db(y):  # 2nd difference at the join against the loud end (99.9 %) of the loop's own
    z = np.concatenate([y[-64:], y[:64]])
    inner = np.percentile(np.abs(np.diff(y, 2)), 99.9)
    return 20 * np.log10(np.abs(np.diff(z, 2))[60:68].max() / inner + 1e-12)


def dip_db(y, fade):  # lowest 10 ms RMS near the join against the whole loop
    if fade < 480:
        return float("nan")

    def r(a):
        return np.sqrt(np.mean(a**2))

    return 20 * np.log10(min(r(y[i : i + 480]) for i in range(0, fade - 479, 48)) / r(y) + 1e-9)


# cut a tone half a period too late: n = whole periods + half
def hole_ms(y, fade):  # how long 10 ms windows stay more than 6 dB under the loop
    def r(a):
        return np.sqrt(np.mean(a**2))

    low = [i for i in range(0, fade - 479, 48) if r(y[i : i + 480]) < r(y) / 2]
    return len(low) * 1.0


def bad_cut(f):
    return int(round((int(f * 0.9) + 0.5) * SR / f))


print("A) no crossfade: worst case cut (half a period off), by signal")
for name, x, n in [
    ("sine 100 Hz", tone(100), bad_cut(100)),
    ("sine 1 kHz", tone(1000), bad_cut(1000)),
    ("sine 5 kHz", tone(5000), bad_cut(5000)),
    ("white noise", noise, 43201),
]:
    y = joined(x, n, 0)
    print(
        f"  {name:12s} value jump/largest step {jump(y):6.2f}   slope-change level {click_db(y):6.1f} dB"
    )

print("B) value matches, slope does not (cut at the mirror point of a 100 Hz sine)")
x = tone(100, np.pi / 4)
n = 43200 + 120  # value at n equals value at 0, direction is reversed
y = joined(x, n, 0)
print(f"  value jump/largest step {jump(y):5.2f}   slope-change level {click_db(y):5.1f} dB")

print("C) crossfade length, 100 Hz sine cut half a period off (tail and head in opposite phase)")
print("   fade ms   jump/step   slope dB   lowest 10 ms RMS dB   ms more than 6 dB down")
n = bad_cut(100)
for ms in (0, 1, 2, 5, 10, 20, 50, 200):
    f = int(ms * SR / 1000)
    y = joined(tone(100), n, f)
    print(
        f"   {ms:6d}   {jump(y):9.2f}   {click_db(y):8.1f}   {dip_db(y, f):8.1f}   {hole_ms(y, f):8.0f}"
    )
print("D) the same on noise")
for ms in (0, 1, 5, 50, 200):
    f = int(ms * SR / 1000)
    y = joined(noise, 43201, f)
    print(f"   {ms:6d}   {jump(y):9.2f}   {click_db(y):8.1f}   {dip_db(y, f):8.1f}")
print("E) control: cut on a whole period, no fade")
y = joined(tone(100), 43200, 0)
print(f"  value jump/largest step {jump(y):5.2f}   slope-change level {click_db(y):5.1f} dB")

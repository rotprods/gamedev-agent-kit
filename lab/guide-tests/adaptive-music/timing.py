"""SIMULATION: when does a bar-synchronous change start, for three ways of asking for it. No engine."""

import numpy as np

SR = 48000
BAR = 4 * 60 / 128  # 1.875 s
rng = np.random.default_rng(7)


def frames(fps, hitch=0.0, secs=1000 * BAR + 5):
    n = int(secs * fps * 1.1)
    d = rng.normal(1 / fps, 0.001, n).clip(0.005)
    d[rng.random(n) < hitch] = 0.150  # a 150 ms stall
    return np.cumsum(d)


def stats(name, err):
    e = np.abs(np.asarray(err)) * 1000
    print(
        f"  {name:52s} mean {e.mean():6.2f} ms  p99 {np.percentile(e, 99):6.2f}  max {e.max():6.2f}"
    )


def polled(ft, block, quantise=True):
    """play() on the first frame at or after the bar; sound starts at the next mix block."""
    bars = BAR * np.arange(1, 1000)
    call = ft[np.searchsorted(ft, bars)]
    start = np.ceil(call * SR / block) * block / SR if quantise else call
    return start - bars


def ahead(ft, look, block):
    """each frame: schedule, with a sample time, every bar closer than `look`. Late ones start next block."""
    bars = BAR * np.arange(1, 1000)
    seen = ft[np.searchsorted(ft, bars - look)]
    soonest = np.ceil(seen * SR / block) * block / SR
    return np.maximum(np.round(bars * SR) / SR, soonest) - bars


for fps in (60, 30):
    for block in (512, 1024):
        ft = frames(fps)
        print(f"{fps} fps, mix block {block} ({1000 * block / SR:.1f} ms), no stalls")
        stats("polled each frame", polled(ft, block))
        stats("  frame delay alone", polled(ft, block, quantise=False))
        stats("scheduled 100 ms ahead", ahead(ft, 0.1, block))
print("60 fps, block 1024, 2 % of frames stall 150 ms")
ft = frames(60, hitch=0.02)
stats("polled each frame", polled(ft, 1024))
for look in (0.05, 0.1, 0.2):
    stats(f"scheduled {int(look * 1000)} ms ahead", ahead(ft, look, 1024))
    print(f"    late starts: {int((ahead(ft, look, 1024) > 0.001).sum())} of 999")

print(
    "drift: next bar counted from the real start instead of from the song clock (60 fps, block 1024)"
)
ft, when, target = frames(60), 0.0, BAR
for bar in range(1, 101):
    call = ft[np.searchsorted(ft, target)]
    when = np.ceil(call * SR / 1024) * 1024 / SR
    target = when + BAR
    if bar in (1, 10, 100):
        print(f"  after {bar:3d} bars: {1000 * (when - bar * BAR):7.1f} ms behind the grid")
print(
    "float32 seconds: step between two values after 1 min / 1 h:",
    f"{np.spacing(np.float32(60)) * SR:.2f} / {np.spacing(np.float32(3600)) * SR:.1f} samples",
)

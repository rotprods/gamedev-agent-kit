#!/usr/bin/env python3
"""Measure a game sound file (PCM WAV). Standard library only.

    python3 check_wav.py FILE.wav [...]                 peak, true peak, loudness, clipping, silence
    python3 check_wav.py --loop [--frames N] FILE.wav   also test the join of a loop
    python3 check_wav.py --self-test                    build good and bad signals and judge them

Exit code 1 if any file fails. A pass is not a listening test.
"""

import argparse
import array
import math
import os
import random
import sys
import tempfile
import wave

SILENT_DB = -70.0  # a file whose peak never passes this is silent
CLIP, CLIP_RUN = 0.999, 3
ORDER = 16  # order of the linear predictor used at the loop join
CLICK_RATIO = 2.0  # join error against the largest error near it
DROP_DB = 18.0  # level lost across the join, end against start
EDGE_S = 0.005


def db(x):
    return 20 * math.log10(x) if x > 0 else -math.inf


def read(path):
    """-> (rate, [channel samples in -1..1])"""
    with wave.open(path, "rb") as w:
        ch, width, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if len(raw) != n * ch * width:
        raise ValueError("the file is shorter than its header says")
    if width == 1:
        data = [(b - 128) / 127 for b in raw]  # 255 is full scale
    elif width == 3:
        data = [
            int.from_bytes(raw[i : i + 3], "little", signed=True) / 8388608
            for i in range(0, len(raw) - 2, 3)
        ]
    else:
        a = array.array("h" if width == 2 else "i", raw)
        if sys.byteorder == "big":
            a.byteswap()
        full = 32768 if width == 2 else 2147483648
        data = [v / full for v in a]
    return rate, [data[c::ch] for c in range(ch)]


def clipped_runs(x):
    runs = run = 0
    for v in x:
        run = run + 1 if abs(v) >= CLIP else 0
        runs += run == CLIP_RUN
    return runs


def true_peak(x, over=4, half=16):
    """Estimate between samples, only around the loud ones."""
    peak = max(map(abs, x), default=0)
    if not peak:
        return 0.0
    taps = []
    for p in range(1, over):
        t = []
        for k in range(-half + 1, half + 1):
            d = k - p / over
            t.append(
                math.sin(math.pi * d) / (math.pi * d) * (0.5 + 0.5 * math.cos(math.pi * d / half))
            )
        taps.append(t)
    n, best = len(x), peak
    # Rank the gaps by a quick guess of their middle: the loudest samples are not beside the peak.
    e = [0.0, *x, 0.0, 0.0]
    guess = [abs(9 * (e[i + 1] + e[i + 2]) - e[i] - e[i + 3]) / 16 for i in range(n)]
    loud = [i for i in range(n) if max(guess[i], abs(x[i])) > 0.5 * peak]
    for j in sorted(loud, key=lambda i: -guess[i])[:8000]:
        seg = [x[m] if 0 <= m < n else 0.0 for m in range(j - half + 1, j + half + 1)]
        for t in taps:
            best = max(best, abs(sum(a * b for a, b in zip(seg, t))))
    return best


def biquad(x, b0, b1, b2, a1, a2):
    y, x1, x2, y1, y2 = [0.0] * len(x), 0.0, 0.0, 0.0, 0.0
    for i, v in enumerate(x):
        o = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, v, y1, o
        y[i] = o
    return y


def k_weight(x, rate):
    """The two filters of ITU-R BS.1770, computed for any sample rate."""
    k = math.tan(math.pi * 1681.974450955533 / rate)
    q, vh = 0.7071752369554196, 10 ** (3.999843853973347 / 20)
    vb = vh**0.4996667741545416
    a0 = 1 + k / q + k * k
    x = biquad(
        x,
        (vh + vb * k / q + k * k) / a0,
        2 * (k * k - vh) / a0,
        (vh - vb * k / q + k * k) / a0,
        2 * (k * k - 1) / a0,
        (1 - k / q + k * k) / a0,
    )
    k = math.tan(math.pi * 38.13547087602444 / rate)
    q = 0.5003270373238773
    a0 = 1 + k / q + k * k
    return biquad(x, 1.0, -2.0, 1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0)


def loudness(channels, rate):
    """Integrated LUFS of mono or stereo. None if shorter than one 400 ms block or all gated."""
    size, hop = int(0.4 * rate), int(0.1 * rate)
    if len(channels) > 2 or len(channels[0]) < size:
        return None
    total = None
    for c in channels:
        s = [v * v for v in k_weight(c, rate)]
        total = s if total is None else [a + b for a, b in zip(total, s)]
    sums = [0.0]
    for v in total:
        sums.append(sums[-1] + v)
    z = [(sums[i + size] - sums[i]) / size for i in range(0, len(total) - size + 1, hop)]

    def lk(p):
        return -0.691 + 10 * math.log10(p) if p > 0 else -math.inf

    z = [p for p in z if lk(p) > -70]
    if not z:
        return None
    gate = lk(sum(z) / len(z)) - 10
    z = [p for p in z if lk(p) > gate]
    return lk(sum(z) / len(z))


def edge_silence(channels, rate, floor_db=-60.0, under_peak_db=-40.0):
    """ms before and after the sound. An offset, or noise 40 dB under the peak, is silence."""
    n = len(channels[0])
    rest = [sum(c) / n for c in channels]
    peak = max(abs(v - r) for c, r in zip(channels, rest) for v in c)
    floor = max(10 ** (floor_db / 20), peak * 10 ** (under_peak_db / 20))

    def loud(i):
        return any(abs(c[i] - r) > floor for c, r in zip(channels, rest))

    lead = next((i for i in range(n) if loud(i)), n)
    tail = next((i for i in range(n) if loud(n - 1 - i)), n)
    return 1000 * lead / rate, 1000 * tail / rate


def predictor(x):
    r = [sum(a * b for a, b in zip(x, x[lag:])) for lag in range(ORDER + 1)]
    r[0] *= 1.000001
    a, err = [1.0] + [0.0] * ORDER, r[0]
    for i in range(1, ORDER + 1):
        if err <= 0:
            break
        k = -sum(a[j] * r[i - j] for j in range(i)) / err
        a = [a[j] + k * a[i - j] if 0 < j <= i else a[j] for j in range(ORDER + 1)]
        err *= 1 - k * k
    return a


def join_click(x, rate):
    """Ratio of the prediction error at the join to the largest error within 20 ms of it.

    The file is taken as a circle, so the join is in the middle of a window. A loud hit
    elsewhere in the file does not move the limit.
    """
    n = len(x)
    w = min(int(0.02 * rate), n // 2 - ORDER)
    seg = x[-(w + ORDER) :] + x[: w + ORDER]
    a = predictor(x)
    e = [abs(sum(a[j] * seg[i - j] for j in range(ORDER + 1))) for i in range(ORDER, len(seg))]
    join = w  # index in e of the first sample of the head
    at = max(e[join : join + 4])
    rest = e[: join - 2] + e[join + ORDER + 2 :]
    near = max(rest, default=0)
    floor = 8 / 32768
    return at / max(near, floor)


def join_drop(x, rate):
    """dB lost from the last 5 ms to the first 5 ms, and the largest such drop inside the file."""
    s = max(1, int(EDGE_S * rate))

    def rms(p):
        return math.sqrt(sum(v * v for v in p) / len(p))

    end, start = rms(x[-s:]), rms(x[:s])
    if db(end) < -45:
        return 0.0, 0.0
    levels = [max(db(rms(x[i : i + s])), -90) for i in range(0, len(x) - s + 1, s)]
    drops = sorted(a - b for a, b in zip(levels, levels[1:]))
    inside = drops[int(0.995 * (len(drops) - 1))] if drops else 0.0
    return db(end) - max(db(start), -90), inside


def check_loop(channels, rate, frames=None):
    bad, note = [], []
    n = len(channels[0])
    if frames is not None and n != frames:
        bad.append(f"length {n} frames, expected {frames}")
    if n < int(0.1 * rate):
        return bad + ["too short to be a loop"], note
    for c, x in enumerate(channels):
        ratio = join_click(x, rate)
        if ratio > CLICK_RATIO:
            bad.append(f"click at the join, channel {c} ({ratio:.1f} times its surroundings)")
        drop, inside = join_drop(x, rate)
        if drop > DROP_DB and drop > inside + 6:
            bad.append(f"level falls {drop:.0f} dB at the join, channel {c}")
    zeros_head = next((i for i in range(n) if any(abs(c[i]) > 2 / 32768 for c in channels)), n)
    zeros_tail = next(
        (i for i in range(n) if any(abs(c[n - 1 - i]) > 2 / 32768 for c in channels)), n
    )
    if max(zeros_head, zeros_tail) > 0.005 * rate:
        note.append(
            f"digital silence at an end ({zeros_head} / {zeros_tail} frames): "
            "padding or a rest?" + (" give --frames" if frames is None else " listen to the join")
        )
    return bad, note


def check(path, args):
    rate, ch = read(path)
    bad, note = [], []
    if not ch[0]:
        return {}, ["empty file"], note
    peak = max(max(map(abs, c)) for c in ch)
    tp = max(true_peak(c) for c in ch)
    lufs = loudness(ch, rate)
    lead, tail = edge_silence(ch, rate)
    facts = dict(
        rate=rate,
        channels=len(ch),
        seconds=round(len(ch[0]) / rate, 3),
        peak_db=round(db(peak), 2),
        true_peak_db=round(db(tp), 2),
        lufs=None if lufs is None else round(lufs, 2),
        lead_ms=round(lead, 1),
        tail_ms=round(tail, 1),
        clipped_runs=sum(clipped_runs(c) for c in ch),
    )
    if db(peak) <= SILENT_DB:
        return facts, ["silent"], note
    if facts["clipped_runs"]:
        bad.append("clipped")
    if db(tp) > args.max_true_peak:
        bad.append(f"true peak above {args.max_true_peak:g} dBTP")
    if args.lufs is not None:
        if lufs is None:
            if len(ch) > 2:
                bad.append("loudness not measured: more than two channels")
            elif facts["seconds"] >= 0.4:
                bad.append("too quiet to measure its loudness")
            else:
                note.append("too short for loudness: match by peak and by ear")
        elif abs(lufs - args.lufs) > args.tolerance:
            bad.append(f"loudness {lufs:.1f}, wanted {args.lufs:g} +-{args.tolerance:g}")
    if args.max_lead_ms is not None and lead > args.max_lead_ms:
        bad.append(f"{lead:.0f} ms of silence at the start")
    if args.loop:
        b, n = check_loop(ch, rate, args.frames)
        bad += b
        note += n
    return facts, bad, note


# ---------------------------------------------------------------- self-test

R = 48000


def write(path, channels, rate=R):
    a = array.array(
        "h", (max(-32768, min(32767, round(v * 32767))) for f in zip(*channels) for v in f)
    )
    if sys.byteorder == "big":
        a.byteswap()
    with wave.open(path, "wb") as w:
        w.setnchannels(len(channels))
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(a.tobytes())


def sine(n, hz, amp=0.5, phase=0.0):
    return [amp * math.sin(2 * math.pi * hz * i / R + phase) for i in range(n)]


def pad(n=R):
    return [
        a + b + c
        for a, b, c in zip(sine(n, 220, 0.2), sine(n, 277, 0.15, 1.0), sine(n, 330, 0.1, 2.0))
    ]


def drums(n=R, seed=1):
    """Kick on 0 and 2, noise snare on 1 and 3, silence at the end."""
    rnd, x = random.Random(seed), [0.0] * n
    beat = n // 4
    for b in range(4):
        for i in range(int(0.2 * R)):
            t = i / R
            if b % 2 == 0:
                v = 0.8 * math.sin(2 * math.pi * 60 * t) * math.exp(-t * 25)
            else:
                v = 0.4 * (rnd.random() * 2 - 1) * math.exp(-t * 30)
            x[b * beat + i] += v
    return x


def noise_bed(n=R, fade=4800, seed=2):
    """Low-passed noise; the run past the end is cross-faded into the head."""
    rnd, y, src = random.Random(seed), 0.0, []
    for _ in range(n + fade):
        y += 0.08 * ((rnd.random() * 2 - 1) - y)
        src.append(y)
    out = src[:n]
    for i in range(fade):
        g = math.pi / 2 * i / fade
        out[i] = src[i] * math.sin(g) + src[n + i] * math.cos(g)
    return out


def square(n=R, hz=100):
    return [0.3 if (i * hz * 2 // R) % 2 == 0 else -0.3 for i in range(n)]


def d_turned():
    d = drums()
    return d[R // 4 :] + d[: R // 4]


def self_test():
    good = {
        "sine, whole periods": sine(R, 440),
        "three tones, whole periods": pad(),
        "drums ending in silence": drums(),
        "noise bed, cross-faded": noise_bed(),
        "square wave, whole periods": square(),
        "quiet sine": sine(R, 100, 0.01),
        "drums starting on a snare": d_turned(),
    }
    d = drums()
    faded = noise_bed()
    for i in range(2400):
        faded[-2400 + i] *= 1 - i / 2400
    bad = {
        "sine cut mid-period": (sine(R - 27, 440), None),
        "three tones cut": (pad()[: R - 137], None),
        "drums cut in the snare (by length)": (d[: 3 * (R // 4) + 900], R),
        "drums cut in the kick (by length)": (d[: 2 * (R // 4) + 900], R),
        "zeros added at the end": (pad() + [0.0] * 1000, R),
        "zeros added at the start": ([0.0] * 1000 + pad(), R),
        "quiet sine cut mid-period": (sine(R - 100, 100, 0.01), None),
        "DC step at the join": ([v + 0.2 * i / R for i, v in enumerate(sine(R, 440))], None),
    }
    args = argparse.Namespace(
        max_true_peak=-1.0, lufs=None, tolerance=2.0, max_lead_ms=None, loop=True, frames=None
    )
    wrong = []
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "t.wav")

        def run(sig, frames=None, **kw):
            write(p, [sig])
            return check(p, argparse.Namespace(**{**vars(args), "frames": frames, **kw}))

        def expect(label, ok):
            print(("  ok    " if ok else "  WRONG ") + label)
            if not ok:
                wrong.append(label)

        print("good loops must pass")
        for name, sig in good.items():
            f, b, _ = run(sig, len(sig))
            expect(f"{name:<34} {b or ''}", not b)
        print("bad loops must fail")
        for name, (sig, frames) in bad.items():
            f, b, _ = run(sig, frames)
            expect(f"{name:<34} {b}", bool(b))
        print("other checks")
        expect("silence is reported", "silent" in run([0.0] * R, loop=False)[1])
        expect(
            "clipping is reported",
            "clipped" in run([max(-1, min(1, v * 3)) for v in sine(R, 440)], loop=False)[1],
        )
        f = run(sine(R, 12000, 1.0 * 0.85, math.pi / 4), loop=False)[0]
        expect(
            "true peak above sample peak ({} / {})".format(f["true_peak_db"], f["peak_db"]),
            f["true_peak_db"] - f["peak_db"] > 2.5,
        )
        f = run([0.0] * 4800 + sine(R, 440), loop=False, max_lead_ms=20)
        expect(
            "silence at the start ({} ms)".format(f[0]["lead_ms"]),
            bool(f[1]) and 99 < f[0]["lead_ms"] < 101,
        )
        rnd = random.Random(3)
        hiss = [0.004 * (rnd.random() * 2 - 1) + 0.05 for _ in range(4800)]
        f = run(hiss + [v + 0.05 for v in sine(R, 440)], loop=False, max_lead_ms=20)
        expect("hiss and offset before the sound are silence", bool(f[1]))
        # Many samples louder than the ones beside the true peak
        mix = sine(R, 100, 0.8) + sine(R // 10, 12000, 0.99, math.pi / 4)
        f = run(mix, loop=False)[0]
        expect(
            "true peak among louder samples ({})".format(f["true_peak_db"]),
            f["true_peak_db"] > -0.5,
        )
        f = run(sine(5 * R, 440, 0.0004), loop=False, lufs=-23.0)
        expect("a long file too quiet for loudness fails", bool(f[1]))
        with wave.open(p, "wb") as w:
            w.setparams((1, 1, R, 0, "NONE", ""))
            w.writeframes(bytes(max(0, min(255, round(128 + 400 * v))) for v in sine(R, 440)))
        b = check(p, argparse.Namespace(**{**vars(args), "loop": False}))[1]
        expect("clipping in 8 bit is reported", "clipped" in b)
        write(p, [sine(R, 440, 0.2)] * 6)
        b = check(p, argparse.Namespace(**{**vars(args), "loop": False, "lufs": -23.0}))[1]
        expect("loudness of six channels is not a pass", bool(b))
        write(p, [sine(R, 440)])
        whole = open(p, "rb").read()
        open(p, "wb").write(whole[: len(whole) // 2])
        try:
            read(p)
            expect("a file cut in two is refused", False)
        except ValueError:
            expect("a file cut in two is refused", True)
        f = run(sine(5 * R, 997, 10 ** (-23 / 20)), loop=False)[0]
        expect(
            "997 Hz at -23 dBFS peak, mono: {} LUFS, wanted -26.0".format(f["lufs"]),
            abs(f["lufs"] + 26.0) < 0.15,
        )

        print("sweep WITHOUT --frames: cuts at random places where the last 5 ms are above -45 dB")
        rnd = random.Random(7)
        for name, sig in (
            ("sine 440", sine(R, 440)),
            ("three tones", pad()),
            ("drums", drums()),
            ("noise bed", noise_bed()),
        ):
            total = hit = 0
            while total < 100:
                m = rnd.randrange(R // 4, R)
                part = sig[:m]
                if db(math.sqrt(sum(v * v for v in part[-240:]) / 240)) < -45:
                    continue
                total += 1
                hit += bool(check_loop([part], R)[0])
            print(f"        {name:<12} caught {hit} of {total}")
    print(f"FAILED: {len(wrong)}" if wrong else "self-test passed")
    return 1 if wrong else 0


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("files", nargs="*")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--loop", action="store_true")
    p.add_argument("--frames", type=int, help="exact length the loop must have")
    p.add_argument("--max-true-peak", type=float, default=-1.0)
    p.add_argument("--lufs", type=float)
    p.add_argument("--tolerance", type=float, default=2.0)
    p.add_argument("--max-lead-ms", type=float)
    a = p.parse_args()
    if a.self_test:
        sys.exit(self_test())
    if a.frames is not None and not a.loop:
        p.error("--frames needs --loop")
    if not a.files:
        p.error("no file")
    failed = False
    for path in a.files:
        try:
            facts, bad, note = check(path, a)
        except (OSError, EOFError, wave.Error, ValueError) as error:
            facts, bad, note = {}, [f"cannot read: {error}"], []
        print(path, " ".join("{}={}".format(*kv) for kv in facts.items()))
        for b in bad:
            print("  FAIL", b)
        for n in note:
            print("  note", n)
        failed |= bool(bad)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

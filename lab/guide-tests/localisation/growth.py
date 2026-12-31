"""Text growth in the translation files of Unciv (MPL-2.0). Usage: growth.py DIR_WITH_PROPERTIES"""

import pathlib
import re
import statistics as st
import sys
import unicodedata

from PIL import ImageFont

LANGS = [
    "German",
    "Spanish",
    "French",
    "Italian",
    "Russian",
    "Polish",
    "Japanese",
    "Simplified_Chinese",
]
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 100)


def load(path):
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or " = " not in line:
            continue
        k, v = line.split(" = ", 1)
        if k.strip() and v.strip():
            out[k] = v
    return out


def clean(s):  # placeholders [x], {x}, <x> are filled at run time: keep only the fixed words
    for _ in range(3):
        s = re.sub(r"\[[^\[\]]*\]|<[^<>]*>", "", s)
    return re.sub(r"\s+", " ", s.replace("{", "").replace("}", "")).strip()


def columns(s):  # East Asian wide characters take two columns
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


data = {l: load(pathlib.Path(sys.argv[1]) / f"{l}.properties") for l in LANGS}
common = set.intersection(*(set(d) for d in data.values()))
keys = [k for k in common if len(clean(k)) >= 2]
print(f"strings translated in all {len(LANGS)} languages: {len(keys)}")


def table(name, ratios):
    q = sorted(ratios)
    return (
        f"{name:19s} n {len(q):5d}  median {st.median(q):4.2f}  p90 {q[int(0.9 * len(q))]:4.2f}  "
        f"p99 {q[int(0.99 * len(q))]:4.2f}  over 1.3x {100 * sum(r > 1.3 for r in q) / len(q):4.1f} %"
    )


def ratios(lang, measure, subset, drop_same=False):
    out = []
    for k in subset:
        a, b = clean(k), clean(data[lang][k])
        if a and b and not (drop_same and a == b):
            out.append(measure(b) / measure(a))
    return out


print("\n1) characters")
for l in LANGS:
    print(table(l, ratios(l, len, keys)))
print("\n2) same strings, other measures (check of the measure itself)")
for l in LANGS:
    if l in ("Japanese", "Simplified_Chinese"):
        print(table(l + " columns", ratios(l, columns, keys)))
    else:
        print(table(l + " pixels", ratios(l, FONT.getlength, keys)))
print("\n3) without entries identical to English")
for l in ("German", "Russian"):
    print(table(l, ratios(l, len, keys, True)))
print("\n4) by English length (characters), German and Russian pooled")
for lo, hi in ((2, 10), (11, 20), (21, 30), (31, 50), (51, 70), (71, 9999)):
    sub = [k for k in keys if lo <= len(clean(k)) <= hi]
    print(table(f"{lo}-{hi}", ratios("German", len, sub) + ratios("Russian", len, sub)))

print(
    "\n5) is the short-string result an effect of the set-up? English 2-10 characters, German + Russian + French + Italian"
)
sub = [k for k in keys if len(clean(k)) <= 10]
for name, measure, drop in (
    ("chars", len, False),
    ("chars, no same", len, True),
    ("pixels, no same", FONT.getlength, True),
):
    r = [
        x for l in ("German", "Russian", "French", "Italian") for x in ratios(l, measure, sub, drop)
    ]
    print(table(name, r), f" mean {st.mean(r):4.2f}")

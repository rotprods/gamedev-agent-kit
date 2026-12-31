"""Smallest colour difference between team colours, normal and simulated colour blindness."""

import itertools

import numpy as np
from colorspacious import cspace_convert, deltaE
from daltonlens import simulate

PALETTES = {
    "naive-6": ["#e53935", "#43a047", "#1e88e5", "#fdd835", "#8e24aa", "#fb8c00"],
    "okabe-ito-6": ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00"],
}
NAMES = {"PROTAN": "protanomaly", "DEUTAN": "deuteranomaly", "TRITAN": "tritanomaly"}


def rgb(h):
    return np.array([int(h[i : i + 2], 16) for i in (1, 3, 5)], float) / 255


def machado(c, kind, sev):
    out = cspace_convert(
        c, {"name": "sRGB1+CVD", "cvd_type": NAMES[kind], "severity": sev}, "sRGB1"
    )
    return np.clip(out, 0, 1)


def other(c, kind, sev):
    sim = simulate.Simulator_Brettel1997()
    img = np.round(c * 255).astype(np.uint8)[None, None, :]
    return sim.simulate_cvd(img, simulate.Deficiency[kind], sev / 100)[0, 0] / 255


def cam(a, b):
    return float(deltaE(a, b))


def cie76(a, b):
    return float(
        np.linalg.norm(cspace_convert(a, "sRGB1", "CIELab") - cspace_convert(b, "sRGB1", "CIELab"))
    )


def worst(cols, metric):
    return min(
        (metric(cols[i], cols[j]), i, j) for i, j in itertools.combinations(range(len(cols)), 2)
    )


for metric_name, metric in (("CAM02-UCS", cam), ("CIE76", cie76)):
    for sim_name, sim in (("Machado2009", machado), ("Brettel1997", other)):
        print(f"\n{metric_name} + {sim_name}: smallest difference (pair)")
        for name, pal in PALETTES.items():
            cols = [rgb(h) for h in pal]
            row = []
            d, i, j = worst(cols, metric)
            row.append(f"normal {d:5.1f}")
            for kind in NAMES:
                d, i, j = worst([sim(c, kind, 100) for c in cols], metric)
                row.append(f"{kind.lower()} {d:5.1f} ({i},{j})")
            print(f"  {name:12s} " + " | ".join(row))

print("\nseverity sweep, Machado + CAM02-UCS, smallest difference over the 3 kinds")
for name, pal in PALETTES.items():
    cols = [rgb(h) for h in pal]
    print(
        f"  {name:12s}",
        " ".join(
            f"{s}:{min(worst([machado(c, k, s) for c in cols], cam)[0] for k in NAMES):.1f}"
            for s in (30, 50, 70, 90, 100)
        ),
    )

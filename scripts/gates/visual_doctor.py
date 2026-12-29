#!/usr/bin/env python3
"""Reject renders of an outdoor scene that are plainly unreadable.

Mean brightness and contrast are not enough: a camera stuck inside a mesh can pass both.
This also looks for sky, for a brown ceiling in the top 18% of the frame and for a frame
that is almost all brown. The thresholds were tuned on one project with sky and earth
tones, so check them against a good and a bad render of yours before trusting the result.

A PASS means "not obviously broken", not "looks good".
"""

from __future__ import annotations

import json
from pathlib import Path

# The bad render these were tuned on measured sky 0.004, top_brown 0.866, brown 0.822.
MIN_SKY_FRAC = 0.08
MAX_TOP_BROWN_FRAC = 0.55
MAX_BROWN_FRAC = 0.72
MIN_WIDTH = 512
MIN_HEIGHT = 512
MIN_MEAN = 0.05
MAX_MEAN = 0.95
MIN_STD = 0.05


def _analyze_arrays(arr) -> dict:
    h, w, _ = arr.shape
    top_h = max(1, int(h * 0.18))
    top = arr[:top_h]
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    sky = (b > r + 0.04) & (b > 0.40) & (g > 0.35)
    brown = (r > g) & (g > b) & (r > 0.25)
    tr, tg, tb = top[:, :, 0], top[:, :, 1], top[:, :, 2]
    top_brown = (tr > tg) & (tg > tb) & (tr > 0.25)
    top_sky = (tb > tr + 0.04) & (tb > 0.40) & (tg > 0.35)
    return {
        "width": int(w),
        "height": int(h),
        "mean_brightness": float(arr.mean()),
        "std_contrast": float(arr.std()),
        "sky_frac": float(sky.mean()),
        "top_sky_frac": float(top_sky.mean()),
        "brown_frac": float(brown.mean()),
        "top_brown_frac": float(top_brown.mean()),
    }


def diagnose(path: Path) -> dict:
    from PIL import Image
    import numpy as np

    img = Image.open(path).convert("RGB")
    arr = np.array(img, dtype="float32") / 255.0
    metrics = _analyze_arrays(arr)
    metrics["path"] = str(path)
    checks = {
        "size_ok": metrics["width"] >= MIN_WIDTH and metrics["height"] >= MIN_HEIGHT,
        "light_ok": MIN_MEAN <= metrics["mean_brightness"] <= MAX_MEAN,
        "contrast_ok": metrics["std_contrast"] >= MIN_STD,
        "horizon_sky_ok": metrics["sky_frac"] >= MIN_SKY_FRAC
        or metrics["top_sky_frac"] >= MIN_SKY_FRAC,
        "no_ceiling_occlusion": metrics["top_brown_frac"] <= MAX_TOP_BROWN_FRAC,
        "not_all_brown": metrics["brown_frac"] <= MAX_BROWN_FRAC,
    }
    metrics["checks"] = checks
    metrics["passed"] = all(checks.values())
    failures = [k for k, v in checks.items() if not v]
    metrics["failures"] = failures
    if not metrics["passed"]:
        metrics["verdict"] = "UNREADABLE"
    else:
        metrics["verdict"] = "READABLE"
    return metrics


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Reject unreadable renders")
    parser.add_argument("--path", type=Path, required=True, help="render to check")
    args = parser.parse_args(argv)
    print("=== VISUAL DOCTOR ===")
    if not args.path.exists():
        payload = {
            "gate": "visual_doctor",
            "result": "FAIL",
            "detail": {"snapshot": "missing", "path": str(args.path)},
        }
        print("FAIL | missing", args.path)
        print(json.dumps(payload, indent=2))
        return 1
    detail = diagnose(args.path)
    result = "PASS" if detail["passed"] else "FAIL"
    print(f"{result} | verdict={detail['verdict']} failures={detail['failures']}")
    print(json.dumps({"gate": "visual_doctor", "result": result, "detail": detail}, indent=2))
    return 0 if detail["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

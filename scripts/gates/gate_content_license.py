#!/usr/bin/env python3
"""Gate: content inbox folder must carry LICENSE.txt or NOTICES.md + MANIFEST.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def check_folder(path: Path) -> tuple[bool, dict]:
    detail: dict = {"path": str(path)}
    if not path.is_dir():
        return False, {**detail, "error": "not_a_directory"}
    license_ok = (path / "LICENSE.txt").exists() or (path / "NOTICES.md").exists()
    manifest = path / "MANIFEST.json"
    manifest_ok = manifest.exists()
    detail["license_ok"] = license_ok
    detail["manifest_ok"] = manifest_ok
    if manifest_ok:
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            detail["source_id"] = data.get("source_id")
            detail["license"] = data.get("license")
            manifest_ok = bool(detail["license"])
        except Exception as e:  # noqa: BLE001
            detail["manifest_parse_error"] = str(e)
            manifest_ok = False
    ok = license_ok and manifest_ok
    return ok, detail


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True, help="Inbox pack folder")
    args = ap.parse_args()
    path = Path(args.path).expanduser().resolve()
    ok, detail = check_folder(path)
    print(
        json.dumps(
            {"gate": "gate_content_license", "result": "PASS" if ok else "FAIL", "detail": detail},
            indent=2,
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

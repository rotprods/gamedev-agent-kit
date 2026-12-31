#!/usr/bin/env python3
"""Download CC0 assets from Poly Haven into a folder that keeps their origin and hashes.

Poly Haven publishes a free, key-less JSON API. This script uses it to search by
category, resolve concrete download URLs at a chosen resolution, fetch the files, and
emit a manifest carrying the source URL, license and SHA-256 of every byte written.

Safety:
  * stdlib only — no third-party HTTP client, no `curl | sh`, no shell out at all.
  * license — the API sends no license field, so CC0 rests on the site-wide license page
    (recorded as `license_basis`). A record that does declare another license is refused.
  * integrity — every file must match the MD5 the API publishes, or nothing is written.
  * no overwrite — an existing file is left alone unless --force is passed.
  * the manifest is the exit gate: `verify` fails on a file that has no manifest entry.

Usage
-----
    # what is available (no writes)
    python3 fetch_polyhaven.py list --type hdris --category night

    # fetch three night HDRIs at 2K into a pack directory
    python3 fetch_polyhaven.py fetch \\
        --type hdris --category night --res 2k --limit 3 \\
        --out assets/hdri

    # fetch specific assets by slug
    python3 fetch_polyhaven.py fetch \\
        --ids blaubeuren_night,cobblestone_street_night --res 2k --out ./hdri

    # a texture brings base colour, OpenGL normal and packed AO/rough/metal; or choose
    python3 fetch_polyhaven.py fetch \\
        --ids green_metal_rust --res 1k --maps Diffuse,nor_dx,Rough --out ./textures

    # verify a pack against its manifest (hashes must match)
    python3 fetch_polyhaven.py verify --out ./hdri

Resolution guidance
-------------------
The default is 2K, a starting point for real time. Nobody measured it: compare 2K and 4K in your
own scene before you pay for the memory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath
from typing import Any, NamedTuple

API = "https://api.polyhaven.com"
UA = "polyhaven-fetcher/1.0"
TIMEOUT = 60
ASSET_TYPES = ("hdris", "textures", "models")
MANIFEST = "MANIFEST.json"
LICENSE_FILE = "LICENSE.txt"
NOTICE = "Assets from Poly Haven (polyhaven.com)"
LICENSE_PAGE = "https://polyhaven.com/license"
DOWNLOAD_HOST = "dl.polyhaven.org"


class RemoteFile(NamedTuple):
    path: str  # relative to the pack directory
    url: str
    md5: str


def _get_json(url: str) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT * 5) as resp:
        return resp.read()


def search(asset_type: str, category: str | None) -> dict[str, dict]:
    """Return {slug: record} for an asset type, optionally filtered by category."""
    if asset_type not in ASSET_TYPES:
        raise SystemExit(f"unknown asset type {asset_type!r}; expected one of {ASSET_TYPES}")
    url = f"{API}/assets?t={asset_type}"
    if category:
        url += f"&c={urllib.parse.quote(category)}"
    return _get_json(url)


def _is_cc0(record: dict) -> bool:
    """Refuse a record that declares any other license. The API sends no license field today;
    a record without one is accepted on the strength of LICENSE_PAGE, not verified per asset."""
    declared = str(record.get("license") or "").strip().upper()
    return declared in {"", "CC0", "CC0-1.0", "PUBLIC DOMAIN"}


def _remote(path: str, node: dict) -> RemoteFile:
    """Build a RemoteFile, refusing any path or host the API should never send."""
    pure = PurePosixPath(path)
    if pure.is_absolute() or ".." in pure.parts or "\\" in path or ":" in path:
        raise ValueError(f"unsafe path from the API: {path!r}")
    url = urllib.parse.urlsplit(node["url"])
    if url.scheme != "https" or url.hostname != DOWNLOAD_HOST:
        raise ValueError(f"unexpected download address: {node['url']!r}")
    return RemoteFile(str(pure), node["url"], node["md5"])


def _at_res(slug: str, by_res: dict, res: str) -> dict:
    if res not in by_res:
        raise ValueError(f"{slug}: resolution {res!r} not offered (have: {sorted(by_res)})")
    return by_res[res]


def _choose_maps(slug: str, files: dict, wanted: list[str] | None) -> list[str]:
    """Map names to download. Names vary per asset, so failures list what there is."""
    offered = {
        name.lower(): name
        for name, by_res in files.items()
        if isinstance(by_res, dict)
        and any({"jpg", "png"} & set(f) for f in by_res.values() if isinstance(f, dict))
    }
    if wanted:
        missing = [m for m in wanted if m.lower() not in offered]
        if missing:
            raise ValueError(f"{slug}: no map {missing} (have: {sorted(offered.values())})")
        return list(dict.fromkeys(offered[m.lower()] for m in wanted))

    colour = [offered[k] for k in sorted(offered) if k.startswith(("diff", "col"))][:1]
    if not colour or "nor_gl" not in offered:
        raise ValueError(
            f"{slug}: no base colour or nor_gl; use --maps (have: {sorted(offered.values())})"
        )
    surface = ["arm"] if "arm" in offered else ["ao", "rough", "metal"]
    return colour + [offered[k] for k in ["nor_gl", *surface] if k in offered]


def resolve_files(slug: str, asset_type: str, res: str, maps: list[str] | None) -> list[RemoteFile]:
    """Return every file an asset needs at a resolution. Raises if any is unavailable."""
    files = _get_json(f"{API}/files/{slug}")

    if asset_type == "hdris":
        formats = _at_res(slug, files["hdri"], res)
        ext = "hdr" if "hdr" in formats else "exr"
        return [_remote(f"{slug}_{res}.{ext}", formats[ext])]

    if asset_type == "models":
        # The .gltf is only an index: geometry and textures are listed under "include".
        gltf = _at_res(slug, files["gltf"], res)["gltf"]
        found = [_remote(f"{slug}/{slug}_{res}.gltf", gltf)]
        for name, node in gltf.get("include", {}).items():
            _remote(name, node)  # check the name on its own, before it gets a prefix
            found.append(_remote(f"{slug}/{name}", node))
        return found

    found = []
    for name in _choose_maps(slug, files, maps):
        formats = _at_res(slug, files[name], res)
        node = formats.get("jpg") or formats.get("png")
        if not node:
            raise ValueError(f"{slug}: no jpg/png for {name} at {res}")
        found.append(
            _remote(f"{slug}/{PurePosixPath(urllib.parse.urlsplit(node['url']).path).name}", node)
        )
    return found


def _md5(data: bytes) -> str:
    return hashlib.md5(data, usedforsecurity=False).hexdigest()


def fetch_asset(out: Path, files: list[RemoteFile], force: bool) -> tuple[dict[str, str], int]:
    """Get one asset, all or nothing. Returns ({path: sha256}, files written)."""
    ready: dict[str, bytes] = {}
    digests: dict[str, str] = {}
    for item in files:
        dest = out / item.path
        if not dest.resolve().is_relative_to(out.resolve()):
            raise ValueError(f"{item.path} leaves the pack directory")
        if dest.exists() and not force:
            data = dest.read_bytes()
            if _md5(data) != item.md5:
                raise ValueError(
                    f"{item.path} exists and differs from upstream; --force to replace"
                )
            print(f"  KEEP {item.path}")
        else:
            data = _get_bytes(item.url)
            if _md5(data) != item.md5:
                raise ValueError(f"{item.path}: MD5 does not match the one the API publishes")
            ready[item.path] = data
        digests[item.path] = hashlib.sha256(data).hexdigest()

    for path, data in ready.items():
        dest = out / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(f"  GET  {path}  ({len(data) / 1_048_576:.1f} MB)")
    return digests, len(ready)


def load_manifest(out: Path) -> dict:
    path = out / MANIFEST
    if path.exists():
        return json.loads(path.read_text())
    return {
        "version": 2,
        "source_id": "polyhaven",
        "license": "CC0",
        "policy": "cc0_only",
        "assets": [],
    }


def foreign_pack(out: Path) -> str | None:
    """Why this folder belongs to somebody else, or None."""
    notice = out / LICENSE_FILE
    if notice.exists() and not notice.read_text(errors="replace").startswith(NOTICE):
        return f"{notice} is not from Poly Haven"
    if load_manifest(out).get("source_id", "polyhaven") != "polyhaven":
        return f"{out / MANIFEST} is not from Poly Haven"
    return None


def write_manifest(out: Path, manifest: dict) -> None:
    (out / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")
    (out / LICENSE_FILE).write_text(f"{NOTICE}, CC0. See {LICENSE_PAGE}\n")


def cmd_list(args: argparse.Namespace) -> int:
    records = search(args.type, args.category)
    for slug, rec in list(records.items())[: args.limit]:
        cats = ",".join(rec.get("categories", []))
        print(f"{slug:34s} | {rec.get('name', '?'):32s} | {cats}")
    print("Data from Poly Haven (polyhaven.com)", file=sys.stderr)
    print(f"\n{len(records)} assets matched (showing up to {args.limit}).", file=sys.stderr)
    return 0


def cmd_fetch(args: argparse.Namespace) -> int:
    out = Path(args.out)
    if reason := foreign_pack(out):
        print(f"{reason}: use another folder. Nothing was written.", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)

    maps = [m.strip() for m in args.maps.split(",") if m.strip()] if args.maps else None
    failed = 0
    if args.ids:
        records = {}
        for slug in dict.fromkeys(s.strip() for s in args.ids.split(",") if s.strip()):
            try:
                if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
                    raise ValueError("not a valid slug")
                records[slug] = _get_json(f"{API}/info/{slug}")
            except (OSError, ValueError) as exc:
                print(f"  FAIL {slug}: {exc}", file=sys.stderr)
                failed += 1
    else:
        records = dict(list(search(args.type, args.category).items())[: args.limit])

    manifest = load_manifest(out)
    manifest["version"] = 2
    manifest.setdefault("source_id", "polyhaven")
    manifest.setdefault("license", "CC0")
    entries = {a["file"]: a for a in manifest["assets"]}
    written = 0

    for slug, rec in records.items():
        if not _is_cc0(rec):
            print(f"  SKIP {slug}: license {rec.get('license')!r} is not CC0", file=sys.stderr)
            failed += 1
            continue
        try:
            asset_type = ASSET_TYPES[rec["type"]]  # the API numbers them in this order
            digests, count = fetch_asset(
                out, resolve_files(slug, asset_type, args.res, maps), args.force
            )
        except (KeyError, IndexError, TypeError, ValueError, OSError) as exc:
            print(f"  FAIL {slug}: {type(exc).__name__}: {exc}", file=sys.stderr)
            failed += 1
            continue
        written += count
        for path, digest in digests.items():
            entries[path] = {
                "id": f"polyhaven-{slug}",
                "file": path,
                "source_url": f"https://polyhaven.com/a/{slug}",
                "license": "CC0",
                "license_basis": LICENSE_PAGE,
                "ai_training": "yes",
                "authors": sorted(rec.get("authors") or {}),
                "type": asset_type,
                "resolution": args.res,
                "sha256": digest,
            }

    if not entries:
        print("No asset was downloaded: no manifest and no licence were written.", file=sys.stderr)
        return 1
    manifest["assets"] = [entries[f] for f in sorted(entries)]
    write_manifest(out, manifest)
    print(
        f"\n{written} file(s) downloaded · {failed} asset(s) failed · "
        f"{len(entries)} file(s) in manifest · {out}/{MANIFEST}"
    )
    return 1 if failed else 0


def cmd_verify(args: argparse.Namespace) -> int:
    out = Path(args.out)
    manifest = load_manifest(out)
    if not manifest["assets"]:
        print(f"no manifest at {out / MANIFEST}", file=sys.stderr)
        return 1

    listed = {a["file"] for a in manifest["assets"]}
    problems = 0

    for asset in manifest["assets"]:
        path = out / asset["file"]
        if not path.exists():
            print(f"  MISSING  {asset['file']}")
            problems += 1
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != asset["sha256"]:
            print(f"  MODIFIED {asset['file']}")
            problems += 1
        else:
            print(f"  OK       {asset['file']}  [{asset['license']}]")

    # On disk but not in the manifest: nobody knows its licence.
    for path in sorted(out.rglob("*")):
        name = path.relative_to(out).as_posix()
        if name not in (MANIFEST, LICENSE_FILE) and path.is_file() and name not in listed:
            print(f"  UNLISTED {name}  <- no manifest entry; licensing unknown")
            problems += 1

    print(f"\n{problems} problem(s).")
    return 1 if problems else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch CC0 assets from Poly Haven with a hashed manifest."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="show matching assets without downloading")
    p_list.add_argument("--type", default="hdris", choices=ASSET_TYPES)
    p_list.add_argument("--category", default=None, help="e.g. night, outdoor, urban, studio")
    p_list.add_argument("--limit", type=int, default=25)
    p_list.set_defaults(func=cmd_list)

    p_fetch = sub.add_parser("fetch", help="download assets and update the manifest")
    p_fetch.add_argument("--type", default="hdris", choices=ASSET_TYPES)
    p_fetch.add_argument("--category", default=None)
    p_fetch.add_argument("--ids", default=None, help="comma-separated slugs; overrides --category")
    p_fetch.add_argument("--res", default="2k", help="2k (default for real-time), 4k, 8k …")
    p_fetch.add_argument(
        "--maps",
        default=None,
        help="textures only: comma-separated maps, e.g. Diffuse,nor_dx,Rough",
    )
    p_fetch.add_argument("--limit", type=int, default=3)
    p_fetch.add_argument("--out", required=True, help="destination pack directory")
    p_fetch.add_argument(
        "--force", action="store_true", help="re-download files that already exist"
    )
    p_fetch.set_defaults(func=cmd_fetch)

    p_verify = sub.add_parser("verify", help="check a pack against its manifest")
    p_verify.add_argument("--out", required=True)
    p_verify.set_defaults(func=cmd_verify)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

"""Offline tests of fetch_polyhaven.py. The fake API copies the shapes of the real answers."""

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / ".claude/skills/third-party-game-assets/scripts/fetch_polyhaven.py"
)
spec = importlib.util.spec_from_file_location("fetch_polyhaven", SCRIPT)
fp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fp)

DL = "https://dl.polyhaven.org/file/ph-assets/"


class FakeSite:
    def __init__(self):
        self.blobs = {}
        self.files = {}
        self.info = {}

    def node(self, path):
        data = f"bytes of {path}".encode()
        self.blobs[DL + path] = data
        return {"size": len(data), "md5": hashlib.md5(data).hexdigest(), "url": DL + path}

    def get_json(self, url):
        kind, slug = url.removeprefix(fp.API + "/").split("/")
        return {"info": self.info, "files": self.files}[kind][slug]

    def get_bytes(self, url):
        return self.blobs[url]


@pytest.fixture
def site(monkeypatch):
    s = FakeSite()
    maps = {
        "Diffuse": "diff",
        "nor_gl": "nor_gl",
        "nor_dx": "nor_dx",
        "arm": "arm",
        "Rough": "rough",
    }
    s.info["rust"] = {"type": 1, "name": "Rust"}
    s.files["rust"] = {k: {"1k": {"jpg": s.node(f"rust/rust_{v}_1k.jpg")}} for k, v in maps.items()}
    s.files["rust"]["gltf"] = {"1k": {"gltf": {**s.node("rust/rust_1k.gltf"), "include": {}}}}
    s.info["crate"] = {"type": 2, "name": "Crate"}
    s.files["crate"] = {
        "Diffuse": {"1k": {"jpg": s.node("crate/crate_diff_1k.jpg")}},
        "gltf": {
            "1k": {
                "gltf": {
                    **s.node("crate/crate_1k.gltf"),
                    "include": {
                        "crate.bin": s.node("crate/crate.bin"),
                        "textures/crate_diff_1k.jpg": s.node("crate/crate_diff_1k.jpg"),
                    },
                }
            }
        },
    }
    s.info["night"] = {"type": 0, "name": "Night"}
    s.files["night"] = {
        "hdri": {"1k": {"hdr": s.node("night_1k.hdr"), "exr": s.node("night_1k.exr")}}
    }
    monkeypatch.setattr(fp, "_get_json", s.get_json)
    monkeypatch.setattr(fp, "_get_bytes", s.get_bytes)
    return s


def run(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["fetch_polyhaven.py", *map(str, args)])
    return fp.main()


def on_disk(out):
    own = {"MANIFEST.json", "LICENSE.txt"}  # written by every run
    return sorted(
        p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file() and p.name not in own
    )


def manifest(out):
    path = out / "MANIFEST.json"  # not written when nothing was downloaded
    return json.loads(path.read_text())["assets"] if path.exists() else []


def test_texture_gets_its_maps(site, monkeypatch, tmp_path):
    assert (
        run(
            monkeypatch,
            "fetch",
            "--type",
            "textures",
            "--ids",
            "rust",
            "--res",
            "1k",
            "--out",
            tmp_path,
        )
        == 0
    )
    assert on_disk(tmp_path) == [
        "rust/rust_arm_1k.jpg",
        "rust/rust_diff_1k.jpg",
        "rust/rust_nor_gl_1k.jpg",
    ]
    assert run(monkeypatch, "verify", "--out", tmp_path) == 0


def test_type_comes_from_the_api_not_from_the_flag(site, monkeypatch, tmp_path):
    run(monkeypatch, "fetch", "--ids", "rust", "--res", "1k", "--out", tmp_path)
    assert {a["type"] for a in manifest(tmp_path)} == {"textures"}


def test_maps_can_be_chosen(site, monkeypatch, tmp_path):
    run(
        monkeypatch,
        "fetch",
        "--ids",
        "rust",
        "--res",
        "1k",
        "--maps",
        "diffuse,nor_dx",
        "--out",
        tmp_path,
    )
    assert on_disk(tmp_path) == ["rust/rust_diff_1k.jpg", "rust/rust_nor_dx_1k.jpg"]


def test_missing_map_fails_and_leaves_nothing(site, monkeypatch, tmp_path):
    assert (
        run(
            monkeypatch,
            "fetch",
            "--ids",
            "rust",
            "--res",
            "1k",
            "--maps",
            "Diffuse,Nope",
            "--out",
            tmp_path,
        )
        == 1
    )
    assert on_disk(tmp_path) == []


def test_without_arm_takes_separate_maps(site, monkeypatch, tmp_path):
    del site.files["rust"]["arm"]
    run(monkeypatch, "fetch", "--ids", "rust", "--res", "1k", "--out", tmp_path)
    assert "rust/rust_rough_1k.jpg" in on_disk(tmp_path)


def test_model_gets_geometry_and_textures(site, monkeypatch, tmp_path):
    assert (
        run(
            monkeypatch,
            "fetch",
            "--type",
            "models",
            "--ids",
            "crate",
            "--res",
            "1k",
            "--out",
            tmp_path,
        )
        == 0
    )
    assert on_disk(tmp_path)[:3] == [
        "crate/crate.bin",
        "crate/crate_1k.gltf",
        "crate/textures/crate_diff_1k.jpg",
    ]
    assert run(monkeypatch, "verify", "--out", tmp_path) == 0


def test_hdri_keeps_its_flat_name(site, monkeypatch, tmp_path):
    assert run(monkeypatch, "fetch", "--ids", "night", "--res", "1k", "--out", tmp_path) == 0
    assert on_disk(tmp_path) == ["night_1k.hdr"]


def test_wrong_md5_is_rejected(site, monkeypatch, tmp_path):
    site.blobs[DL + "rust/rust_arm_1k.jpg"] = b"changed on the way"
    assert run(monkeypatch, "fetch", "--ids", "rust", "--res", "1k", "--out", tmp_path) == 1
    assert on_disk(tmp_path) == []
    assert manifest(tmp_path) == []


def test_existing_different_file_is_not_adopted(site, monkeypatch, tmp_path):
    (tmp_path / "night_1k.hdr").write_bytes(b"somebody else's file")
    assert run(monkeypatch, "fetch", "--ids", "night", "--res", "1k", "--out", tmp_path) == 1
    assert (tmp_path / "night_1k.hdr").read_bytes() == b"somebody else's file"
    assert manifest(tmp_path) == []


@pytest.mark.parametrize("name", ["../evil.bin", "/tmp/evil.bin", "a/../../evil.bin"])
def test_include_cannot_leave_the_pack(site, monkeypatch, tmp_path, name):
    site.files["crate"]["gltf"]["1k"]["gltf"]["include"][name] = site.node("evil.bin")
    out = tmp_path / "pack"
    assert run(monkeypatch, "fetch", "--ids", "crate", "--res", "1k", "--out", out) == 1
    assert on_disk(tmp_path) == []


def test_download_only_from_poly_haven(site, monkeypatch, tmp_path):
    site.files["night"]["hdri"]["1k"]["hdr"]["url"] = "https://example.com/night_1k.hdr"
    assert run(monkeypatch, "fetch", "--ids", "night", "--res", "1k", "--out", tmp_path) == 1


def test_declared_other_licence_is_skipped(site, monkeypatch, tmp_path):
    site.info["night"]["license"] = "CC-BY-4.0"
    assert run(monkeypatch, "fetch", "--ids", "night", "--res", "1k", "--out", tmp_path) == 1
    assert manifest(tmp_path) == []


def test_manifest_says_where_the_licence_comes_from(site, monkeypatch, tmp_path):
    run(monkeypatch, "fetch", "--ids", "night", "--res", "1k", "--out", tmp_path)
    assert manifest(tmp_path)[0]["license_basis"] == "https://polyhaven.com/license"


def test_verify_finds_unlisted_file_in_a_subfolder(site, monkeypatch, tmp_path):
    run(monkeypatch, "fetch", "--ids", "rust", "--res", "1k", "--out", tmp_path)
    (tmp_path / "rust" / "extra.jpg").write_bytes(b"x")
    assert run(monkeypatch, "verify", "--out", tmp_path) == 1


def test_verify_reads_manifests_from_the_first_version(monkeypatch, tmp_path):
    (tmp_path / "night_1k.hdr").write_bytes(b"old")
    entry = {
        "id": "polyhaven-night",
        "file": "night_1k.hdr",
        "license": "CC0",
        "sha256": hashlib.sha256(b"old").hexdigest(),
    }
    (tmp_path / "MANIFEST.json").write_text(json.dumps({"version": 1, "assets": [entry]}))
    assert run(monkeypatch, "verify", "--out", tmp_path) == 0


def test_pack_has_the_files_that_a_licence_gate_reads(tmp_path):
    fp.write_manifest(tmp_path, fp.load_manifest(tmp_path))
    data = json.loads((tmp_path / "MANIFEST.json").read_text())
    assert data["license"] == "CC0" and data["source_id"] == "polyhaven"
    assert (tmp_path / "LICENSE.txt").exists()


def test_the_licence_of_somebody_else_is_not_replaced(site, monkeypatch, tmp_path):
    (tmp_path / "LICENSE.txt").write_text("CC BY 4.0, by another author")
    assert run(monkeypatch, "fetch", "--ids", "night", "--res", "1k", "--out", tmp_path) == 1
    assert [f.name for f in tmp_path.iterdir()] == ["LICENSE.txt"]
    assert "another author" in (tmp_path / "LICENSE.txt").read_text()


def test_no_licence_is_written_when_nothing_was_downloaded(site, monkeypatch, tmp_path):
    site.blobs = {url: b"changed" for url in site.blobs}
    assert run(monkeypatch, "fetch", "--ids", "night", "--res", "1k", "--out", tmp_path) == 1
    assert not list(tmp_path.iterdir())

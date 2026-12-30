"""Tests for the scripts that keep the repository honest."""

import importlib.util
import socket
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def docs(tmp_path, monkeypatch):
    """validate_all, looking at a folder that holds a single document."""
    module = load("scripts/validate_all.py")

    def check(text):
        (tmp_path / "README.md").write_text(text)
        with monkeypatch.context() as patch:
            patch.setattr(module, "ROOT", tmp_path)
            return module.check_docs()

    return check


def test_real_names_pass(docs):
    assert docs("Use `execute_blender_code` and `rql-query`.") == []


def test_invented_names_fail(docs):
    assert len(docs("Use `create_object`, then `scene-explode`.")) == 2


def test_code_blocks_are_not_checked(docs):
    assert docs("```python\ncreate_object()\n`create_object`\n```") == []


def test_invented_action_fails():
    module = load("scripts/validate_all.py")
    if not module.source_of("manage_scene"):
        pytest.skip("submodules are not checked out")
    assert not module.bad_action("manage_scene", "get_hierarchy")
    assert module.bad_action("manage_scene", "teleport")


def test_links_to_this_repository_must_exist(tmp_path, monkeypatch):
    module = load("scripts/validate_all.py")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    (tmp_path / "real.md").write_text("x")
    page = tmp_path / "README.md"
    page.write_text(
        f"[a]({module.PUBLIC}/blob/main/real.md#part) [b](https://example.com/blob/main/no)"
    )
    assert module.check_paths() == []
    page.write_text(f"[a]({module.PUBLIC}/blob/main/gone.md)")
    assert module.check_paths() == ["README.md: link to 'gone.md' on GitHub is broken"]


def test_check_public_finds_private_things(tmp_path, monkeypatch, capsys):
    module = load("scripts/check_public.py")
    key = "ghp_" + "a" * 36
    files = {
        "path.md": "see /Users/" + "someone/project",
        "token.txt": key,
        ".env": "A=1",
        "words.md": "the Secret Client",
        "share.md": "https://" + "d1abc2.cloudfront.net/game.zip",
        "fine.md": "see /Users/<you>/project and /home/user/x",
        ".private-words": "secret client\n",
    }
    for name, text in files.items():
        (tmp_path / name).write_text(text)
    (tmp_path / "link").symlink_to("/etc")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    names = [n for n in files if n != ".private-words"] + ["link"]
    monkeypatch.setattr(module, "tracked", lambda: names)
    assert module.main() == 1
    out = capsys.readouterr().out
    assert "6 problems" in out
    assert "fine.md" not in out
    assert key not in out


def test_roundtrip_places_a_model(tmp_path):
    module = load("lab/bridges/godot-blender/roundtrip.py")
    project = tmp_path / "game"
    project.mkdir()
    (project / "project.godot").write_text("")
    glb = tmp_path / "SM_Crate_01.glb"
    glb.write_bytes(b"glTF" + bytes(20))
    module.place(glb, project)
    scene = (project / "scenes" / "SM_Crate_01.tscn").read_text()
    assert 'path="res://assets/props/SM_Crate_01.glb"' in scene
    with pytest.raises(ValueError, match="--force"):
        module.place(glb, project)
    module.place(glb, project, force=True)


@pytest.mark.parametrize(
    "name,data", [("bad name.glb", b"glTF"), ("fake.glb", b"PK\x03\x04"), ("gone.glb", None)]
)
def test_roundtrip_rejects_bad_files(tmp_path, name, data):
    module = load("lab/bridges/godot-blender/roundtrip.py")
    (tmp_path / "project.godot").write_text("")
    if data is not None:
        (tmp_path / name).write_bytes(data)
    with pytest.raises(ValueError):
        module.place(tmp_path / name, tmp_path)


def test_mcp_status_sees_a_listening_port():
    module = load("scripts/mcp_status.py")
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        port = server.getsockname()[1]
        assert module.listening(port)
    assert not module.listening(port)


def test_blender_plan_quotes_text_from_the_spec():
    module = load("lab/bridges/img2threejs-blender/connector.py")
    name = "x'); import os; ('"
    result = module.Img2ThreeJSBlenderConnector().forge_to_blender(
        {"model": {"name": name, "materials": [{"name": name}]}}
    )
    for command in result["commands"]:
        assert command["tool"] == "execute_blender_code"
        compile(command["params"]["code"], "plan", "exec")
        assert "\nimport os" not in command["params"]["code"]
        assert repr(name) in command["params"]["code"]


def test_licence_gate_needs_a_licence(tmp_path):
    module = load("scripts/gates/gate_content_license.py")
    (tmp_path / "LICENSE.txt").write_text("CC0")
    (tmp_path / "MANIFEST.json").write_text('{"source_id": "x"}')
    assert not module.check_folder(tmp_path)[0]
    (tmp_path / "MANIFEST.json").write_text('{"source_id": "x", "license": "CC0-1.0"}')
    assert module.check_folder(tmp_path)[0]


def test_mcp_status_does_not_count_one_listener_twice(monkeypatch, capsys):
    module = load("scripts/mcp_status.py")
    monkeypatch.setattr(module, "listening", lambda port: True)
    monkeypatch.setitem(module.PORTS, "blender", (9876, "get_scene_info"))
    monkeypatch.setitem(module.PORTS, "houdini", (9876, "get_scene_info"))
    monkeypatch.setattr(sys, "argv", ["mcp_status.py", "blender", "houdini"])
    assert module.main() == 1
    monkeypatch.setitem(module.PORTS, "houdini", (9877, "get_scene_info"))
    assert module.main() == 0


def test_actions_are_looked_up_in_the_pinned_source():
    if not any((ROOT / "upstream" / "mcp-unity").glob("*")):
        pytest.skip("submodules not checked out")
    module = load("scripts/validate_all.py")
    missing = [name for name in module.ALL_TOOLS if not module.source_of(name)]
    assert missing == []
    assert module.bad_action("manage_scene", "no_such_action")
    assert not module.bad_action("manage_scene", "get_hierarchy")

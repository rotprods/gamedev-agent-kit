"""The reader that studies a repository at a distance."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("study", ROOT / "lab/source-study/study.py")
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)

FILES = {
    "README.md": "# Demo\nSee [the core](src/core.py)\n",
    "src/core.py": "from .maths import add\n\nWIDTH = 42  # texels\nprint(add(1, 2))\n",
    "src/maths.py": "def add(a, b):\n    return a + b\n",
    "node_modules/x/index.js": "import 'y'\n",
    "docs/readme_zh.md": "translated\n",
    "model.glb": "binary",
}


@pytest.fixture
def repo(monkeypatch, tmp_path):
    tree = [{"path": p, "type": "blob", "size": len(t)} for p, t in FILES.items()]
    monkeypatch.setattr(
        study, "api", lambda path: {"sha": "abc123", "tree": tree, "truncated": False}
    )
    monkeypatch.setattr(study, "fetch", lambda source, commit, path: FILES.get(path))
    out = tmp_path / "map.json"
    assert study.main(["map", "me/demo", "-o", str(out)]) == 0
    return out


def test_map_keeps_what_is_worth_reading(repo):
    data = json.loads(repo.read_text())
    assert [f["path"] for f in data["files"]] == ["README.md", "src/core.py", "src/maths.py"]
    assert data["commit"] == "abc123"
    assert data["skipped"] == {"media or other": 1, "translation": 1, "vendored or built": 1}


def test_map_links_files_that_use_each_other(repo):
    data = json.loads(repo.read_text())
    assert ["src/core.py", "src/maths.py"] in data["links"]
    assert ["README.md", "src/core.py"] in data["links"]
    assert {f["path"]: f["used_by"] for f in data["files"]}["src/maths.py"] == 1


def test_the_ledger_holds_only_what_was_shown(repo, tmp_path, capsys):
    ledger = tmp_path / "ledger.jsonl"
    study.main(["read", str(repo), str(ledger), "src/core.py:1-2", "gone.py"])
    shown = capsys.readouterr().out
    assert (
        "from .maths import add" in shown and "WIDTH" not in shown and "not found: gone.py" in shown
    )
    assert [json.loads(x) for x in ledger.read_text().splitlines()] == [["src/core.py", 1, 2, 4]]


def test_a_full_page_says_where_to_go_on(repo, tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(study, "PAGE", 45)
    ledger = tmp_path / "ledger.jsonl"
    study.main(["read", str(repo), str(ledger), "src/core.py", "src/maths.py"])
    assert "go on with: src/core.py:3-4 src/maths.py" in capsys.readouterr().out
    assert json.loads(ledger.read_text()) == ["src/core.py", 1, 2, 4]


def claim(**change):
    return {"title": "Width", "file": "src/core.py", "line": 3, "quote": "WIDTH = 42", **change}


@pytest.mark.parametrize(
    ("change", "fault"),
    [
        ({}, None),
        ({"quote": "WIDTH = 43"}, "is not in the file"),
        ({"quote": "WIDTH = 42", "line": 40}, "is on another line"),
        ({"quote": "42"}, "is too short"),
        ({"file": "src/none.py"}, "no such file"),
    ],
)
def test_every_quote_is_looked_up_again(repo, change, fault):
    found = study.wrong_quotes(json.loads(repo.read_text()), [claim(**change)])
    assert (fault is None and found == []) or fault in found[0]


def test_coverage_counts_a_line_once(repo, tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text('["src/maths.py", 1, 2, 2]\n["src/maths.py", 1, 1, 2]\n')
    seen = study.coverage(json.loads(repo.read_text()), [ledger])
    assert seen["files_whole"] == 1 and seen["files_opened"] == 1
    assert seen["read_bytes"] == len(FILES["src/maths.py"])


def test_every_published_source_has_its_page():
    assert study.main(["pages", "--check"]) == 0


def test_published_sources_are_sound():
    for path in sorted((ROOT / "lab/source-study/sources").glob("*.json")):
        assert study.faults(json.loads(path.read_text(encoding="utf-8"))) == [], path.name


def test_a_page_is_out_of_date_when_its_source_changes(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(study, "SOURCES", tmp_path / "s")
    monkeypatch.setattr(study, "PAGES", tmp_path / "p")
    (tmp_path / "s").mkdir()
    good = {
        "source": "me/demo", "commit": "abc123", "licence": "MIT", "verdict": "learn", "why": "Shows one thing.",
        "read": {"text_kb": 10, "read_kb": 5}, "date": "2026-12-31",
        "graph": {"nodes": [{"id": "a", "label": 'A "one"', "does": "x", "file": "src/core.py"}, {"id": "b", "label": "B", "does": "y", "file": "src/maths.py"}],
                  "edges": [{"from": "a", "to": "b", "rel": "calls", "why": "adds"}]},
        "claims": [{"title": "Width", "kind": "number", "text": "42 texels.", "why": "w", "how_to_check": "c", "file": "src/core.py", "line": 3, "value": 3}],
        "not_read": [{"what": "tests", "why": "repeat the code"}],
    }  # fmt: skip
    (tmp_path / "s/me-demo.json").write_text(json.dumps(good))
    assert study.main(["pages"]) == 0
    page = (tmp_path / "p/me-demo.md").read_text()
    assert (
        "https://github.com/me/demo/blob/abc123/src/core.py#L3" in page
        and "```mermaid" in page
        and "50 %" in page
    )
    assert study.main(["pages", "--check"]) == 0
    good["why"] = "Shows two things."
    (tmp_path / "s/me-demo.json").write_text(json.dumps(good))
    assert study.main(["pages", "--check"]) == 1
    good["graph"]["edges"][0]["to"] = "nowhere"
    assert "nowhere" in study.faults(good)[0]


def test_an_unknown_language_is_named_and_can_be_added(repo, tmp_path, capsys, monkeypatch):
    monkeypatch.setitem(FILES, "src/gauge.rt", "fn gap() {}\n")
    tree = [{"path": p, "type": "blob", "size": len(t)} for p, t in FILES.items()]
    monkeypatch.setattr(study, "api", lambda path: {"sha": "abc123", "tree": tree})
    out = tmp_path / "other.json"
    study.main(["map", "me/demo", "-o", str(out)])
    assert ".rt" in capsys.readouterr().out
    study.main(["map", "me/demo", "-o", str(out), "--also", "rt"])
    assert "src/gauge.rt" in [f["path"] for f in json.loads(out.read_text())["files"]]


def test_reading_outside_the_map_is_said(repo, tmp_path, capsys):
    ledger, notes = tmp_path / "ledger.jsonl", tmp_path / "notes.json"
    study.main(["read", str(repo), str(ledger), "docs/readme_zh.md"])
    notes.write_text(json.dumps({"claims": [claim()]}))
    capsys.readouterr()
    study.main(["check", str(repo), str(notes), str(ledger)])
    assert "not on the map: docs/readme_zh.md" in capsys.readouterr().out


def test_text_of_others_makes_no_link():
    assert "](" not in study.text("write [word](/phonemes/) and <b>")
    assert "<" not in study.text("write [word](/phonemes/) and <b>")

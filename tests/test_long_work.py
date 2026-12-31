"""Tests of the three programs of templates/long_work."""

import importlib.util
import json
import subprocess
import uuid
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent / "templates/long_work"


def load(name):
    spec = importlib.util.spec_from_file_location(name, FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


receipt, branch, warn = map(load, ("receipt", "check_branch", "warn_before_compact"))


@pytest.fixture
def repo(tmp_path):
    def git(*args):
        return subprocess.run(
            ["git", "-C", tmp_path, *args], check=True, capture_output=True, text=True
        ).stdout

    def save(**files):
        for name, text in files.items():
            path = tmp_path / name.replace("__", "/").replace("_dot_", ".")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        git("add", "-A")
        git("commit", "-qm", "x")

    git("init", "-q", "-b", "main")
    for key, value in {"user.name": "t", "user.email": "t@example.com"}.items():
        git("config", key, value)
    git("config", "commit.gpgsign", "false")
    return tmp_path, git, save


def test_receipt(repo):
    root, _, save = repo
    said = {"did": "build", "result": "fine", "by": "me"}
    save(piece__a_dot_py="1", piece__ñ_dot_json="{}", piece__READ_dot_md="x", other__b_dot_py="1")
    assert receipt.look(root, "piece")[0] == 2
    receipt.write(root, "piece", **said, extra=["other/b.py"])
    assert receipt.look(root, "piece")[0] == 0
    save(piece__READ_dot_md="another text")
    assert receipt.look(root, "piece")[0] == 0
    (root / "piece/a.py").write_text("2")
    assert "not committed" in receipt.look(root, "piece")[1]
    with pytest.raises(SystemExit):
        receipt.write(root, "piece", **said)
    save(other__b_dot_py="2")
    assert "other/b.py" in receipt.look(root, "piece")[1]
    receipt.write(root, "piece", **said, passed=False)
    assert "FAILED" in receipt.look(root, "piece")[1]
    receipt.write(root, "piece", **said)
    save(piece__new_dot_py="1")
    assert receipt.look(root, "piece")[0] == 1


CASES = {
    "good": ({"b_dot_md": "fine\n"}, ""),
    "empty": ({}, "changes nothing"),
    "clash": ({"a_dot_md": "branch\n"}, "clashes with main"),
    "heavy": ({"p_dot_txt": "x" * 2_000_001}, "2.0 MB"),
    "marks": ({"c_dot_md": "<<<<<<< HEAD\na\n"}, "nobody solved"),
    "tests": ({"broken": "1\n"}, "tests fail once joined"),
}


@pytest.mark.parametrize("name", CASES)
def test_branch(repo, name):
    root, git, save = repo
    files, expected = CASES[name]
    save(a_dot_md="one\n")
    git("checkout", "-qb", "work")
    if files:
        save(**files)
    git("checkout", "-q", "main")
    save(a_dot_md="main\n", new_dot_md="from main\n")
    # the test needs a file that only main has: it shows that the joined result is what is tested
    errors, _ = branch.check(root, "main", "work", "test -f new.md && test ! -f broken")
    assert (not errors) if not expected else (len(errors) == 1 and expected in errors[0])
    assert git("worktree", "list").count("\n") == 1


def test_branch_warns_of_another_branch(repo):
    root, git, save = repo
    save(a_dot_md="one\n")
    for name in ("first", "second"):
        git("checkout", "-qb", name, "main")
        save(b_dot_md=name)
    errors, notes = branch.check(root, "main", "first", "true", ["second"])
    assert not errors and "clashes with second" in notes[0]
    with pytest.raises(SystemExit):  # a branch that does not exist is not "no clash"
        branch.check(root, "main", "first", "true", ["gone"])


@pytest.fixture
def chat(tmp_path):
    made = []

    def new(window=None):
        path = tmp_path / uuid.uuid4().hex
        call = {
            "hook_event_name": "PostToolUse",
            "session_id": str(path),
            "transcript_path": str(path),
        }
        call |= {"context_window": {"context_window_size": window}} if window else {}
        made.append(path)

        def add(text):
            with path.open("a") as log:
                log.write(text)
            return warn.answer(call)

        return add

    yield new
    for path in made:
        warn.state_file(path).unlink(missing_ok=True)


def used(n, **more):
    usage = {"input_tokens": 1, "cache_read_input_tokens": n - 1}
    return json.dumps({"type": "assistant", "message": {"usage": usage}, **more}) + "\n"


def test_warns_once_and_learns_the_real_limit(chat):
    add = chat(1_000_000)
    assert add(used(200_000)) == ""
    assert "NEXT.md" in add(used(280_000))
    assert add(used(300_000)) == ""
    data = {"trigger": "auto", "preTokens": 367_000, "postTokens": 40_000}
    add(json.dumps({"subtype": "compact_boundary", "compactMetadata": data}) + "\n")
    assert add(used(300_000)) == ""
    assert "367000" in add(used(315_000))


def test_does_not_count_subagents_or_half_lines(chat):
    add = chat(200_000)
    assert add(used(190_000, isSidechain=True)) == ""
    assert add(used(150_000)[:-1]) == ""
    assert add("\n") != ""


def test_other_events(chat):
    assert "word by word" in warn.answer({"hook_event_name": "PreCompact"})
    start = {"hook_event_name": "SessionStart"}
    assert "NEXT.md" in warn.answer({**start, "source": "compact"})
    assert warn.answer({**start, "source": "startup"}) == ""
    assert warn.answer({"hook_event_name": "PostToolUse", "agent_id": "x"}) == ""


def test_example_settings_name_the_program():
    hooks = json.loads((FOLDER / "settings.example.json").read_text())["hooks"]
    assert set(hooks) == {"PostToolUse", "PreCompact", "SessionStart"}
    assert all("warn_before_compact.py" in json.dumps(rows) for rows in hooks.values())

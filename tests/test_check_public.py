"""Tests for scripts/check_public.py: each kind of private thing has to be seen failing.

Everything here is invented, and is put together from pieces so that the check does not find it in this file.
"""

import io
import os
import shutil
import struct
import subprocess

import pytest
from test_tools import ROOT, load

AT = "@"
MAIL = "jane.doe" + AT + "mail-provider.com"
SAFE = "123+someone" + AT + "users.noreply.github.com"
NOTHING = "0" * 40


def git(repo, *args, mail=SAFE, committer=None, check=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env |= {"GIT_AUTHOR_NAME": "a", "GIT_COMMITTER_NAME": "a", "GIT_CONFIG_GLOBAL": "/dev/null"}
    env |= {"GIT_AUTHOR_EMAIL": mail, "GIT_COMMITTER_EMAIL": committer or mail}
    command = ["git", "-c", "init.defaultBranch=main", *args]
    done = subprocess.run(command, cwd=repo, env=env, capture_output=True, text=True)
    assert not check or done.returncode == 0, done.stderr
    return done


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A clean repository whose first commit is already on the remote `origin`."""
    for name in [n for n in os.environ if n.startswith("GIT_") or n.startswith("KIT_PRIVATE")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    git(tmp_path, "init", "-q", "--bare", "remote.git")
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-q")
    (path / "README.md").write_text("Hello. Write to me" + AT + "example.com\n")
    git(path, "add", "README.md")
    git(path, "commit", "-q", "-m", "first")
    git(path, "remote", "add", "origin", str(tmp_path / "remote.git"))
    git(path, "push", "-q", "origin", "main")
    return path


@pytest.fixture
def run(repo, monkeypatch, capsys):
    module = load("scripts/check_public.py")
    monkeypatch.setattr(module, "ROOT", repo)

    def check(*args, stdin=""):
        monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
        code = module.main(list(args))
        return code, capsys.readouterr().out

    return check


def commit(repo, name="notes.md", data="fine", message="add notes", **who):
    (repo / name).write_bytes(data if isinstance(data, bytes) else data.encode())
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", message, **who)


def test_a_good_repository_passes(repo, run):
    commit(
        repo,
        data="git"
        + AT
        + "github.com:a/b.git icon"
        + AT
        + "2x.png pkg"
        + AT
        + "1.2.3 /home/user/x https://claude.ai/code",
    )
    code, out = run()
    assert code == 0, out
    assert "0 problems" in out


PRIVATE = {
    "email address": [MAIL, "a" + AT + "mail.es", "https://bob:hunter2" + AT + "host.com/x"],
    "private storage link": [
        "https://drive.google" + ".com/file/d/" + "1aB" * 9 + "/view",
        "https://drive.google" + ".com/drive/u/0/folders/" + "1aB" * 9,
        "https://docs.google" + ".com/document/d/" + "1aB" * 9 + "/edit",
        "https://drive.google" + ".com/open?id=" + "1aB" * 9,
        "https://photos.app" + ".goo.gl/abcdefghij",
    ],
    "chat session link": [
        "https://claude" + ".ai/code/session_" + "01Ab" * 6,
        "https://claude" + ".ai/chat/0f0f0f0f-1111",
        "https://chatgpt" + ".com/share/0f0f0f0f-1111",
        "session_" + "01Ab" * 6,
    ],
    "home folder": [
        "/Users/" + "jane/work",
        "cd /home/" + "jane",
        "C:\\Users\\" + "jane",
        "C:\\\\Users\\\\" + "jane\\\\x",
        "~/.claude/projects/-Users-" + "jane-work",
    ],
    "token": [
        "ghp_" + "a1" * 18,
        "sk-ant-" + "a1" * 20,
        "AKIA" + "A1" * 8,
        "npm_" + "a1" * 18,
        "hf_" + "a1" * 17,
        "glpat-" + "a1" * 10,
        "sk_live_" + "a1" * 12,
        "GOCSPX-" + "a1" * 14,
        "eyJ" + "a1" * 10 + ".eyJ" + "a1" * 10 + "." + "a1" * 10,
        "https://hooks.slack" + ".com/services/T000/B000/" + "a1" * 12,
        "api_key = " + '"' + "a1B2" * 6 + '"',
    ],
    "private key": ["-----BEGIN OPENSSH " + "PRIVATE KEY-----"],
}


@pytest.mark.parametrize("label,text", [(k, t) for k, texts in PRIVATE.items() for t in texts])
def test_finds_private_text_and_does_not_print_it(repo, run, label, text):
    (repo / "notes.md").write_text(f"one\n{text}\n")
    code, out = run()
    assert code == 1
    assert f"notes.md:2: {label}" in out
    assert text not in out


def test_finds_text_saved_as_utf16(repo, run):
    (repo / "notes.txt").write_bytes(MAIL.encode("utf-16"))
    assert run()[0] == 1


def tiff(order, gps=True):
    """The smallest EXIF block with a latitude, or with a time stamp only."""
    head = (b"II*\0" if order == "<" else b"MM\0*") + struct.pack(order + "I", 8)
    main = struct.pack(order + "HHHIII", 1, 0x8825, 4, 1, 26, 0)
    tag = 2 if gps else 29
    return head + main + struct.pack(order + "HHHIII", 1, tag, 5, 3, 44, 0) + bytes(24)


@pytest.mark.parametrize("order", ["<", ">"])
def test_finds_the_place_in_a_photo(repo, run, order):
    (repo / "photo.jpg").write_bytes(b"\xff\xd8\xff\xe1\0\x60Exif\0\0" + tiff(order))
    code, out = run()
    assert code == 1
    assert "photo.jpg: GPS position" in out


@pytest.mark.parametrize(
    "data",
    [
        b'\xff\xd8\0<x exif:GPSLatitude="38,1.0N"/>',
        b"\0\0ftypqt  \xa9xyz\0\x12\x15\xc7+38.0000-001.0000/",
    ],
)
def test_finds_the_place_in_other_metadata(repo, run, data):
    (repo / "clip.bin").write_bytes(data)
    assert "GPS position" in run()[1]


@pytest.mark.parametrize(
    "block", [tiff("<", gps=False), tiff("<")[:30], b"II*\0\xff\xff\xff\xff", b""]
)
def test_a_photo_without_a_place_passes(repo, run, block):
    (repo / "photo.jpg").write_bytes(b"\xff\xd8\xff\xe1\0\x60Exif\0\0" + block)
    code, out = run()
    assert code == 0, out


@pytest.mark.parametrize("who", [{"mail": MAIL}, {"committer": MAIL}])
def test_finds_a_personal_address_in_a_commit(repo, run, who):
    commit(repo, **who)
    code, out = run()
    assert code == 1
    assert "commit " in out and "email address" in out
    assert MAIL not in out


@pytest.mark.parametrize("text", [MAIL, "https://claude" + ".ai/code/session_" + "01Ab" * 6])
def test_finds_private_text_in_a_message(repo, run, text):
    commit(repo, message="add notes\n\n" + text)
    code, out = run()
    assert code == 1
    assert text not in out


def test_finds_a_file_that_a_later_commit_deleted(repo, run):
    commit(repo, name="old.md", data=MAIL)
    git(repo, "rm", "-q", "old.md")
    git(repo, "commit", "-q", "-m", "remove it")
    code, out = run()
    assert code == 1
    assert "old.md:1: email address (in the commits)" in out


def test_ignores_commits_that_are_already_public(repo, run):
    commit(repo, message="add " + MAIL)
    git(repo, "push", "-q", "origin", "main")
    assert run()[0] == 0


def test_a_commit_on_another_remote_is_not_public_yet(repo, run, tmp_path):
    commit(repo, message="add " + MAIL)
    git(tmp_path, "init", "-q", "--bare", "private.git")
    git(repo, "remote", "add", "private", str(tmp_path / "private.git"))
    git(repo, "push", "-q", "private", "main")
    assert run()[0] == 1


def test_before_a_push_it_looks_at_what_is_pushed(repo, run):
    git(repo, "switch", "-q", "-c", "other")
    commit(repo, message="add " + MAIL)
    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "switch", "-q", "main")
    assert run()[0] == 0
    line = f"refs/heads/other {sha} refs/heads/other {NOTHING}\n"
    assert run("--pre-push", "origin", stdin=line)[0] == 1
    assert run("--pre-push", "origin", stdin=f"(delete) {NOTHING} refs/heads/other {sha}\n")[0] == 0


def test_before_a_push_it_looks_at_a_tag(repo, run):
    git(repo, "tag", "-a", "v1", "-m", "write to " + MAIL)
    sha = git(repo, "rev-parse", "v1").stdout.strip()
    code, out = run("--pre-push", "origin", stdin=f"refs/tags/v1 {sha} refs/tags/v1 {NOTHING}\n")
    assert code == 1
    assert "tag " in out


def words(tmp_path, text):
    path = tmp_path / "config/gamedev-agent-kit/private-words.txt"
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")


@pytest.mark.parametrize(
    "text", ["the moon-harbour plan", "MOON HARBOUR", "MoonHarbour", "mo\u0301on_harbour"]
)
def test_finds_your_own_words(repo, run, tmp_path, text):
    words(tmp_path, "# a comment\n\nMoon Harbour\n")
    (repo / "notes.md").write_text(text, encoding="utf-8")
    code, out = run()
    assert code == 1
    assert "notes.md:1: private word" in out
    assert "arbour" not in out.lower()


def test_a_short_word_counts_only_when_it_stands_alone(repo, run, tmp_path):
    words(tmp_path, "Ana\n")
    (repo / "notes.md").write_text("banana")
    assert run()[0] == 0
    (repo / "notes.md").write_text("for ana.")
    assert run()[0] == 1


def test_words_from_the_environment(repo, run, tmp_path, monkeypatch):
    monkeypatch.setenv("KIT_PRIVATE_WORDS", "Moon Harbour,Other Thing")
    (repo / "notes.md").write_text("other thing")
    assert run()[0] == 1
    monkeypatch.delenv("KIT_PRIVATE_WORDS")
    (tmp_path / "mine.txt").write_text("other thing")
    monkeypatch.setenv("KIT_PRIVATE_WORDS_FILE", str(tmp_path / "mine.txt"))
    assert run()[0] == 1


def test_names_of_files_and_branches_are_checked_and_not_printed(repo, run, tmp_path):
    words(tmp_path, "Moon Harbour\n")
    (repo / "moon-harbour.md").write_text("fine")
    git(repo, "switch", "-q", "-c", "feat/moon-harbour")
    code, out = run()
    assert code == 1
    assert "(file name)" in out and "branch name" in out
    assert "arbour" not in out


def test_without_a_list_it_warns_and_passes(repo, run):
    code, out = run()
    assert code == 0
    assert "WARN" in out and "private-words.txt" in out


def test_the_list_may_not_be_in_the_repository(repo, run):
    commit(repo, name=".private-words", data="something\n")
    code, out = run()
    assert code == 1
    assert ".private-words: list of private words" in out


def test_the_hook_stops_a_push(repo, tmp_path):
    (repo / "scripts").mkdir()
    for name in ("check_public.py", "install_local_ci_hook.sh"):
        shutil.copy(ROOT / "scripts" / name, repo / "scripts" / name)
    (repo / "scripts/ci_local.sh").write_text("echo all the other checks\n")
    (repo / "scripts/sync_docs.py").write_text("")
    git(repo, "add", "scripts")
    git(repo, "commit", "-q", "-m", "add scripts")
    done = subprocess.run(
        ["bash", "scripts/install_local_ci_hook.sh"], cwd=repo, capture_output=True, text=True
    )
    assert done.returncode == 0, done.stderr
    done = git(repo, "push", "origin", "main", check=False)
    assert done.returncode == 0, done.stderr
    commit(repo, mail=MAIL)
    done = git(repo, "push", "origin", "main", check=False)
    assert done.returncode != 0
    assert "email address" in done.stdout + done.stderr
    assert git(tmp_path / "remote.git", "log", "--oneline", "main").stdout.count("\n") == 2

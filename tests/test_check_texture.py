"""Test of check_texture.py, of the skill game-asset-conventions. Without numpy and Pillow, it is skipped."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / ".claude/skills/game-asset-conventions/scripts/check_texture.py"
)

pytest.importorskip("numpy")
pytest.importorskip("PIL")


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def test_selftest_finds_each_fault():
    done = run("--self-test")
    assert "23 of 23" in done.stdout, done.stdout + done.stderr
    assert done.returncode == 0


def test_green_without_height_is_a_wrong_command():
    assert run("any.png", "--kind", "normal", "--green", "up").returncode == 2

"""Test of check_gaps.py, of the skill check-prop-geometry. It needs bpy: without it, it is skipped."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / ".claude/skills/check-prop-geometry/scripts/check_gaps.py"
)

pytest.importorskip("bpy")


def test_selftest_finds_each_fault():
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--", "--selftest"], capture_output=True, text=True
    )
    assert "SELFTEST 17/17" in done.stdout, done.stdout + done.stderr
    assert done.returncode == 0


def test_a_list_or_a_model_that_cannot_be_read_is_not_a_fault_of_the_model(tmp_path):
    (tmp_path / "parts.json").write_text('{"a": {"on": null}}')
    (tmp_path / "bad.json").write_text("{")
    for names in (("none.json", "x.blend"), ("bad.json", "x.blend"), ("parts.json", "none.blend")):
        files = [str(tmp_path / name) for name in names]
        done = subprocess.run(
            [sys.executable, str(SCRIPT), "--", *files], capture_output=True, text=True
        )
        assert done.returncode == 2, names
        assert "Traceback" not in done.stderr

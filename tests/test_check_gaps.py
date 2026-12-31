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
    assert "SELFTEST 13/13" in done.stdout, done.stdout + done.stderr
    assert done.returncode == 0

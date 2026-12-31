"""Test of check_wav.py, of the skill game-audio-check. Its self-test builds good and bad sounds."""

import subprocess
import sys
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parent.parent / ".claude/skills/game-audio-check/scripts/check_wav.py"
)


def test_the_self_test_passes():
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--self-test"], capture_output=True, text=True
    )
    assert done.returncode == 0, done.stdout


def test_a_file_that_is_not_a_sound_fails(tmp_path):
    bad = tmp_path / "x.wav"
    bad.write_text("this is not a sound")
    done = subprocess.run([sys.executable, str(SCRIPT), str(bad)], capture_output=True, text=True)
    assert done.returncode == 1
    assert "cannot read" in done.stdout


def test_frames_without_loop_is_a_wrong_command():
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--frames", "100", "x.wav"], capture_output=True, text=True
    )
    assert done.returncode == 2

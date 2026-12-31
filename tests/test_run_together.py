"""The runner behind scripts/ci_local.sh: a hidden failure here would hide every other one."""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "scripts/run_together.py"


def run(steps, *options):
    return subprocess.run(
        [sys.executable, RUN, *options], input=steps, capture_output=True, text=True, timeout=30
    )


def test_all_pass():
    done = run("One | echo hello\nTwo | true\n")
    assert done.returncode == 0
    assert done.stdout.rstrip().endswith("All checks passed")
    assert "hello" not in done.stdout


def test_one_that_fails_is_named_with_its_last_lines():
    done = run("Good | true\nBad one | for i in $(seq 90); do echo line$i; done; exit 3\n")
    assert done.returncode == 1
    assert "All checks passed" not in done.stdout
    assert "FAILED Bad one" in done.stdout
    assert "line90" in done.stdout and "line1\n" not in done.stdout


def test_a_fast_failure_does_not_hide_a_slow_one():
    done = run("Fast | exit 1\nSlow | sleep 0.5; echo tail; exit 1\nGood | true\n")
    assert done.returncode == 1
    assert "FAILED Fast" in done.stdout and "FAILED Slow" in done.stdout
    assert "2 of 3 checks failed" in done.stdout


def test_a_command_that_does_not_exist_fails():
    assert run("Typo | no-such-program-here\n").returncode == 1


def test_no_steps_is_not_a_pass():
    for steps in ("\n", "no bar in this line\n"):
        done = run(steps)
        assert done.returncode == 2 and "no check" in done.stdout


def test_they_run_at_the_same_time_and_one_by_one_when_asked():
    steps = "A | sleep 1\nB | sleep 1\n"
    start = time.monotonic()
    assert run(steps, "--jobs", "2").returncode == 0
    assert time.monotonic() - start < 1.9
    start = time.monotonic()
    assert run(steps, "--one-by-one").returncode == 0
    assert time.monotonic() - start > 1.9


def test_the_three_parts_hold_every_browser_test_once():
    def ids(*options):
        done = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider"]
            + ["tests/test_drive_game.py", *options],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        return [line for line in done.stdout.splitlines() if "::" in line]

    parts = [ids("--part", f"{k}/3") for k in (1, 2, 3)]
    assert sorted(sum(parts, [])) == sorted(ids())
    assert min(map(len, parts)) > 0

#!/usr/bin/env python3
"""Run several checks at the same time and show only what failed.

    printf 'Lint | ruff check .\nTests | pytest -q\n' | python3 scripts/run_together.py

Each line of the input is a name, a bar and a command for bash. Every check runs to its end, also when
another one has failed. `--one-by-one` runs them in order, for a machine with little memory.
Exit code 0: all passed. 1: at least one failed. 2: there was nothing to run.
"""

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def run(name, command):
    start = time.monotonic()
    done = subprocess.run(
        ["bash", "-o", "pipefail", "-c", command],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
    )
    return name, command, done.returncode, done.stdout, time.monotonic() - start


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--one-by-one", action="store_true")
    parser.add_argument("--jobs", type=int, help="how many at once: the cores, and at least 2")
    parser.add_argument("--lines", type=int, default=40, help="lines to show of what failed")
    o = parser.parse_args()
    steps = [line.split("|", 1) for line in sys.stdin if line.strip()]
    if not steps or any(len(step) != 2 or not step[1].strip() for step in steps):
        print("There is no check to run: write each line as: name | command")
        return 2
    jobs = 1 if o.one_by_one else max(o.jobs or os.cpu_count() or 2, 1 if o.jobs else 2)
    failed = 0
    with ThreadPoolExecutor(jobs) as pool:
        for job in as_completed([pool.submit(run, n.strip(), c.strip()) for n, c in steps]):
            name, command, code, output, seconds = job.result()
            if not code:
                print(f"ok      {name} ({seconds:.0f} s)", flush=True)
                continue
            failed += 1
            tail = "\n".join(output.splitlines()[-o.lines :])
            print(
                f"\nFAILED {name} ({seconds:.0f} s, exit code {code}): {command}\n{tail}\n",
                flush=True,
            )
    print(f"\n{failed} of {len(steps)} checks failed" if failed else "\nAll checks passed")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())

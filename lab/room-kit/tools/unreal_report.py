#!/usr/bin/env python3
"""Reads the report of the Unreal automation tests. Exit 0 = the test ran and passed.

Usage: unreal_report.py <index.json> <full path of the test>
"""

import json
import sys


def main():
    path, test = sys.argv[1:]
    try:
        with open(path, encoding="utf-8-sig") as f:
            report = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"{test}: FAIL. There is no report to read ({type(e).__name__})")
    states = [t.get("state") for t in report.get("tests", []) if t.get("fullTestPath") == test]
    pending = [k for k in ("failed", "notRun", "inProcess") if report.get(k, 0) != 0]
    if states != ["Success"] or pending:
        found = states or "the test was not found"
        sys.exit(f"{test}: FAIL. State: {found}. Not zero: {pending or 'nothing'}")
    print(f"{test}: Success")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""What is missing on this computer to compile the plugin. Changes nothing.

"tools/unreal.sh doctor" runs it.

Usage: unreal_doctor.py <folder that holds Engine/> <Mac|Linux|Win64>
"""

import json
import pathlib
import re
import shutil
import subprocess
import sys

bad = 0


def say(ok, what, fix=""):
    global bad
    bad += not ok
    print(("ok      " if ok else "MISSING ") + what + ("" if ok or not fix else f". {fix}"))


def run(*command):
    try:
        r = subprocess.run(command, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return False, ""
    return r.returncode == 0, r.stdout.strip()


def numbers(text):
    """Always three numbers, so that 26.0 and 26.0.0 are the same."""
    found = [int(x) for x in re.findall(r"\d+", text)[:3]]
    return tuple(found + [0] * (3 - len(found)))


def read_json(path):
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))


def check_xcode(root):
    print("note    macOS " + run("sw_vers", "-productVersion")[1])
    folder = run("xcode-select", "-p")[1] or "none"
    ok, out = run("xcodebuild", "-version")
    say(ok, f"full Xcode ({folder})", "The command line tools are not enough: install Xcode")
    if not ok:
        return
    version = numbers(out.split("\n")[0])
    name = ".".join(map(str, version))
    limits = root / "Engine/Config/Apple/Apple_SDK.json"  # the versions that this engine accepts
    data = read_json(limits) if limits.exists() else {}
    low, high = data.get("MinVersion"), data.get("MaxVersion")
    if low and high:
        inside = numbers(low) <= version <= numbers(high)
        best = data.get("MainVersion", "one of those")
        say(inside, f"Xcode {name}. This engine takes {low} to {high}", f"Use {best}")
    else:
        print(f"note    Xcode {name}. The engine does not say which versions it takes")
    if version[:2] == (26, 4):
        print("note    Epic says that Xcode 26.4 does not work with Unreal 5.8")
    ready = run("xcodebuild", "-checkFirstLaunchStatus")[0]
    say(ready, "Xcode set up", "Open Xcode once and accept the licence")
    if version[0] >= 26:
        metal = run("xcrun", "metal", "--version")[0]
        say(metal, "Metal compiler", "xcodebuild -downloadComponent MetalToolchain")


def main():
    root, host = pathlib.Path(sys.argv[1]), sys.argv[2]
    v = read_json(root / "Engine/Build/Build.version")
    engine = (v["MajorVersion"], v["MinorVersion"], v["PatchVersion"])
    say(engine >= (5, 5), "Unreal " + ".".join(map(str, engine)), "The plugin needs 5.5 or later")
    say(bool(shutil.which("timeout")), "timeout", "On macOS: brew install coreutils")
    print(f"note    {shutil.disk_usage(root).free / 1e9:.0f} GB free where the engine is")
    if host == "Mac":
        check_xcode(root)
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()

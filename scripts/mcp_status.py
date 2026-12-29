#!/usr/bin/env python3
"""Say which editors are listening for their MCP server.

Usage:
  python3 scripts/mcp_status.py                   # all of them
  python3 scripts/mcp_status.py blender godot     # exit 1 unless these are ready

It opens a TCP connection to the default local port and closes it. That shows that something is
listening there, not that it is the right program: call a read-only tool to be sure.
"""

from __future__ import annotations

import argparse
import os
import shutil
import socket
import sys

PORTS = {
    "blender": (int(os.environ.get("BLENDER_PORT", "9876")), "get_scene_info"),
    "houdini": (int(os.environ.get("HOUDINI_PORT", "9876")), "get_scene_info"),
    "unreal": (55557, "get_actors_in_level"),
    "epic-unreal": (8000, "the read-only tools of Epic's plugin"),
    "unity": (8080, "manage_editor or read_console"),
}


def listening(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    except OSError:
        return False


def godot_binary() -> str | None:
    path = os.environ.get("GODOT_PATH")
    if path:
        return path if os.access(path, os.X_OK) else None
    return shutil.which("godot") or shutil.which("godot4")


def main() -> int:
    names = [*PORTS, "godot"]
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("names", nargs="*", metavar="name", help=", ".join(names))
    args = parser.parse_args()
    unknown = set(args.names) - set(names)
    if unknown:
        parser.error(f"unknown: {', '.join(sorted(unknown))}. Choose from {', '.join(names)}")
    ready = True
    same_port = PORTS["blender"][0] == PORTS["houdini"][0]
    for name in args.names or names:
        if name == "godot":
            binary = godot_binary()
            ok, detail = bool(binary), binary or "not found: set GODOT_PATH"
        else:
            port, probe = PORTS[name]
            ok = listening(port)
            detail = f"port {port}" + (f", now call {probe}" if ok else ", nothing listening")
        shared = {"blender", "houdini"} <= set(args.names) and same_port
        if ok and shared and name in ("blender", "houdini"):
            ok, detail = False, f"port {port} answers, but both programs are set to it"
        ready &= ok
        print(f"{'READY' if ok else 'DOWN ':5} {name:12} {detail}")
    if not args.names or {"blender", "houdini"} <= set(args.names):
        if same_port:
            print("note: Blender and Houdini share a port. Move one, then set BLENDER_PORT or")
            print("      HOUDINI_PORT. Only this script reads HOUDINI_PORT.")
    print("DaVinci Resolve has no port: use the tool resolve_control with the action get_version.")
    return 0 if ready or not args.names else 1


if __name__ == "__main__":
    sys.exit(main())

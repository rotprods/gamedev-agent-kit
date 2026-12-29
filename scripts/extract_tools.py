#!/usr/bin/env python3
"""Extract the real tool list of every MCP from its source code.

Reads the pinned submodules and writes:
  docs/tool_registry.json   machine-readable, one entry per tool with file:line
  docs/TOOL_REGISTRY.md      the same list for people

Nothing here is typed by hand, so the registry cannot list a tool that does not exist.

Usage:
  python3 scripts/extract_tools.py           # regenerate both files
  python3 scripts/extract_tools.py --check   # exit 1 if they are out of date
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "docs" / "tool_registry.json"
MARKDOWN = ROOT / "docs" / "TOOL_REGISTRY.md"
UPSTREAM = "upstream"


def _summary(text: str | None) -> str:
    """First sentence of a description, on one line."""
    flat = " ".join((text or "").split())
    first = re.split(r"(?<=[.!?])\s", flat, maxsplit=1)[0]
    return first if len(first) <= 160 else first[:157].rstrip() + "..."


def _constant(node: ast.AST | None) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def python_tools(base: Path, files: list[Path], decorator: str) -> list[dict]:
    """Functions decorated with `@decorator(...)` or `@x.decorator(...)`."""
    tools = []
    for path in files:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for deco in node.decorator_list:
                call = deco if isinstance(deco, ast.Call) else None
                target = call.func if call else deco
                if getattr(target, "attr", getattr(target, "id", None)) != decorator:
                    continue
                kwargs = {k.arg: _constant(k.value) for k in call.keywords} if call else {}
                tools.append(
                    {
                        "name": kwargs.get("name") or node.name,
                        "source": f"{path.relative_to(base).as_posix()}:{node.lineno}",
                        "summary": _summary(kwargs.get("description") or ast.get_docstring(node)),
                    }
                )
    return tools


def unity_coplay(base: Path) -> list[dict]:
    files = sorted((base / "Server/src/services/tools").rglob("*.py"))
    return python_tools(base, files, "mcp_for_unity_tool")


def fastmcp(*relative: str):
    def extract(base: Path) -> list[dict]:
        return python_tools(base, [base / r for r in relative], "tool")

    return extract


def godot(base: Path) -> list[dict]:
    path = base / "src/index.ts"
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r"name: '([a-z_]+)',\s*description:\s*'((?:[^'\\]|\\.)*)'")
    return [
        {
            "name": m.group(1),
            "source": f"src/index.ts:{text.count(chr(10), 0, m.start()) + 1}",
            "summary": _summary(m.group(2)),
        }
        for m in pattern.finditer(text)
    ]


def unity_ivan(base: Path) -> list[dict]:
    """C# methods carrying `[AiTool(<id>, Title = "...")]`; ids are usually constants."""
    files = [
        p
        for p in sorted((base / "Unity-MCP-Plugin").rglob("*.cs"))
        if not {"Tests", "Tests~"} & set(p.relative_to(base).parts)
    ]
    texts = {p: p.read_text(encoding="utf-8-sig", errors="replace") for p in files}
    constants: dict[str, str] = {}
    for text in texts.values():
        constants.update(re.findall(r'const string (\w+)\s*=\s*"([^"]+)"', text))
    attribute = re.compile(r'\[AiTool\s*\(\s*(?:"([^"]+)"|(\w+))\s*(?:,\s*Title\s*=\s*"([^"]*)")?')
    tools = []
    for path, text in texts.items():
        for m in attribute.finditer(text):
            name = m.group(1) or constants.get(m.group(2))
            if name:
                line = text.count("\n", 0, m.start()) + 1
                source = f"{path.relative_to(base).as_posix()}:{line}"
                tools.append({"name": name, "source": source, "summary": m.group(3) or ""})
    return tools


def forge(base: Path) -> list[dict]:
    """img2threejs is a script pipeline, not an MCP server: one entry per script that can be run."""
    tools = []
    for path in sorted(base.glob("forge/stage*/*.py")):
        if path.name.startswith("_"):
            continue
        text = path.read_text(encoding="utf-8")
        if "__main__" not in text:
            continue  # a module that other scripts import
        doc = ast.get_docstring(ast.parse(text))
        source = f"{path.relative_to(base).as_posix()}:1"
        tools.append({"name": path.stem, "source": source, "summary": _summary(doc)})
    return tools


MCPS = {
    "mcp-unity": ("Unity (CoplayDev)", "MCP server", unity_coplay),
    "mcp-unity-ivan": ("Unity (IvanMurzak)", "MCP server", unity_ivan),
    "mcp-unreal": (
        "Unreal Engine (local server)",
        "MCP server",
        fastmcp("Python/unreal_mcp_server_advanced.py"),
    ),
    "mcp-blender": ("Blender", "MCP server", fastmcp("src/blender_mcp/server.py")),
    "mcp-houdini": ("Houdini", "MCP server", fastmcp("houdini_mcp_server.py")),
    "mcp-davinci-resolve": (
        "DaVinci Resolve (compound server)",
        "MCP server",
        fastmcp("src/server.py"),
    ),
    "mcp-godot": ("Godot", "MCP server", godot),
    "mcp-img2threejs": ("img2threejs", "script pipeline", forge),
}


def build() -> dict:
    registry: dict = {"generated_by": "scripts/extract_tools.py", "mcps": {}}
    for directory, (label, kind, extract) in MCPS.items():
        base = ROOT / UPSTREAM / directory
        if not any(base.glob("*")):
            sys.exit(f"{UPSTREAM}/{directory} is empty. Run: git submodule update --init")
        unique = {t["name"]: t for t in extract(base)}
        if not unique:
            sys.exit(f"{directory}: no tools found, its source layout may have changed")
        registry["mcps"][directory] = {
            "label": label,
            "kind": kind,
            "count": len(unique),
            "tools": [unique[name] for name in sorted(unique)],
        }
    registry["total"] = sum(m["count"] for m in registry["mcps"].values())
    return registry


def to_markdown(registry: dict) -> str:
    out = [
        "# Tool registry",
        "",
        "<!-- Generated by scripts/extract_tools.py. Do not edit by hand. -->",
        "",
        "Every tool below was read from the source code of the pinned submodules.",
        f"Total: **{registry['total']}**.",
        "",
        "| System | Directory | Kind | Tools |",
        "|---|---|---|---|",
    ]
    for directory, mcp in registry["mcps"].items():
        out.append(
            f"| {mcp['label']} | `{UPSTREAM}/{directory}` | {mcp['kind']} | {mcp['count']} |"
        )
    for directory, mcp in registry["mcps"].items():
        out += ["", f"## {mcp['label']}", "", "| Tool | What it does | Source |", "|---|---|---|"]
        for tool in mcp["tools"]:
            summary = tool["summary"].replace("|", "\\|").replace("<", "&lt;")
            out.append(
                f"| `{tool['name']}` | {summary} | `{UPSTREAM}/{directory}/{tool['source']}` |"
            )
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if the files are out of date")
    args = parser.parse_args()
    registry = build()
    wanted = {
        REGISTRY: json.dumps(registry, indent=2, ensure_ascii=False) + "\n",
        MARKDOWN: to_markdown(registry),
    }
    stale = [
        p for p, text in wanted.items() if not p.exists() or p.read_text(encoding="utf-8") != text
    ]
    if args.check:
        for path in stale:
            print(f"OUT OF DATE: {path.relative_to(ROOT)} (run scripts/extract_tools.py)")
        print(f"{registry['total']} tools in source")
        return 1 if stale else 0
    for path in stale:
        path.write_text(wanted[path], encoding="utf-8")
    for directory, mcp in registry["mcps"].items():
        print(f"{mcp['count']:4d}  {directory}")
    print(f"{registry['total']:4d}  total")
    return 0


if __name__ == "__main__":
    sys.exit(main())

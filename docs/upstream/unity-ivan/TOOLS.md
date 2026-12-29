# Unity MCP (IvanMurzak) — AI Game Developer — Audit & Integration

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

## Overview
**Repo**: [IvanMurzak/Unity-MCP](https://github.com/IvanMurzak/Unity-MCP)
**Purpose**: AI-powered game development assistant for Editor & Runtime
**Type**: MCP Server + Unity Plugin
**Language**: C# (Unity) + TypeScript (CLI)
**Plugin**: UPM Package `com.ivanmurzak.unity.mcp`
**CLI**: `unity-mcp-cli` (npm)
**License**: Apache 2.0

## Tools

26 at the pinned commit. Version 1.0 replaced about 60 tools, one for each action, with three:

| Tool | For |
|---|---|
| `rql-query` | read scenes, objects, assets, console, editor, profiler and lighting |
| `rql-mutate` | change them. `dry_run` shows the result without doing it |
| `rql-schema` | describe sources, types, members and calls |

The rest: `csharp-exec`, `tests-run`, four `screenshot-*` tools, four `package-*` tools, `assetstore-library`,
`assetstore-add`, script files, and tools that show or hide other tools. `script-execute` still works as an old
name of `csharp-exec`. Upstream has a table from each old tool to its query in `default-mcp-tools.md`.

## Runtime

The same tools can run inside a finished game. Player builds leave the plugin out unless the project
defines `UNITY_MCP_RUNTIME`.

## Command line

Version 2.4.0 of `unity-mcp-cli`: `install-plugin`, `open`, `close`, `compile`, `test`, `rql`, `exec`, `run-tool`,
`setup-mcp`, `setup-skills`, `install-extension`, `login`, `status`, `update` and others. `setup-mcp` uses the
cloud service unless you add `--transport stdio`.

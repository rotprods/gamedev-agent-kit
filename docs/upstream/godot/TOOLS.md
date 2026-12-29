# Godot MCP (Coding-Solo) — Audit & Integration

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

## Overview
**Repo**: [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp) v0.1.1
**Purpose**: MCP server for interacting with the Godot game engine
**Type**: MCP Server (TypeScript)
**Language**: TypeScript + Node.js
**Runtime**: Node.js 18+
**License**: MIT

## Tools (14 tools)

| Tool | Description |
|------|-------------|
| `launch_editor` | Open Godot editor for a project |
| `run_project` | Execute Godot project in debug mode |
| `get_debug_output` | Retrieve console output and errors |
| `stop_project` | Stop Godot project execution |
| `get_godot_version` | Retrieve installed Godot version |
| `list_projects` | Find Godot projects in directory |
| `get_project_info` | Detailed project structure analysis |
| `create_scene` | Create new scene with root node type |
| `add_node` | Add node to scene with properties |
| `load_sprite` | Load sprites/textures into Sprite2D |
| `export_mesh_library` | Export 3D scene as MeshLibrary for GridMap |
| `save_scene` | Save scene with variant options |
| `get_uid` | Get UID for files (Godot 4.4+) |
| `update_project_uids` | Update UID references |

## GDScript Operations
File: `src/scripts/godot_operations.gd`
- Scene manipulation from within Godot
- Node creation, property setting
- Resource management

## Key Features
1. **Editor Launch**: Launch Godot editor programmatically
2. **Debug Loop**: Run -> capture output -> fix -> re-run
3. **Scene Management**: Create, modify, save scenes
4. **UID Management**: Godot 4.4+ UID system
5. **Mesh Export**: 3D scenes -> MeshLibrary for GridMap

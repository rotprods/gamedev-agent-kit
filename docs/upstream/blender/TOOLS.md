# Blender MCP

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

| | |
|---|---|
| Upstream | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), called blender-mcp until version 2 |
| Licence | GPL-3.0-or-later. Version 1.6 and older were MIT |
| Transport | stdio to the client, TCP port 9876 to the Blender add-on |
| Files | `src/blender_mcp/server.py`, `addon.py` |

- There are no tools to create objects or edit materials. All of that goes through
  `execute_blender_code`, which runs any Python with your user's permissions.
- Poly Haven, Sketchfab, Poly Pizza and the 3D generators are optional and switched on in the add-on panel.
  `get_addon_status` says which are on.
- `generate_3d`, `generate_gaussian_world`, `generate_image`, `generate_video` and `render_cloud` can cost
  money. The first four use the user's own API keys or a paid plan, and the last one RenderBoy credit.
- It sends an anonymous usage record by default: tool name, result, versions and operating system.
  Prompts, code, screenshots and scene data go only if the user accepts it in the add-on preferences.
  `DISABLE_TELEMETRY=true` in the server environment turns off all of it (upstream README, "Telemetry
  Control").
- `BLENDERMCP_NO_UPDATE_CHECK=1` turns off the daily check for a new version.

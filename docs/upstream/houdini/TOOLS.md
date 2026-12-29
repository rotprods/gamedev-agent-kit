# Houdini MCP

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

| | |
|---|---|
| Upstream | [capoomgit/houdini-mcp](https://github.com/capoomgit/houdini-mcp) |
| Licence | MIT |
| Transport | stdio to the client, TCP port 9876 to the Houdini plugin |
| Files | `houdini_mcp_server.py`, `server.py`, `HoudiniMCPRender.py` |

- Default port 9876 is also Blender's. To run both, start this one with `--port` and change the plugin
  to match.
- The VEX tools report compile errors in the same call.
- Tools that start with `opus_` call an external paid service.
- `render_path` defaults to `C:/temp/`. Always pass it on macOS and Linux.

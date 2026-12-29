# Unreal Engine MCP

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

| | |
|---|---|
| Upstream | [flopperam/unreal-engine-mcp](https://github.com/flopperam/unreal-engine-mcp) |
| Licence | MIT according to its README. There is no LICENSE file at the pinned commit |
| Transport | stdio to the client, TCP port 55557 to the UnrealMCP plugin |
| Files | `Python/unreal_mcp_server_advanced.py`, `Python/helpers/`, `UnrealMCP/` |

- The upstream repository documents two servers. This submodule holds the **local** one. The hosted one
  is a separate product with different tools.
- The four skills under `skills/` describe the hosted server: names such as `bp_create` or
  `scene_query` do not exist in the local one.
- No tools for asset import, landscape, Niagara, sequencer or rendering.
- No automated tests for the local server.

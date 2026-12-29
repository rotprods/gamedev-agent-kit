# TPL_T2_unreal_usd

Starter Unreal project with Epic's own experimental MCP plugin and Fab enabled.

| File | Purpose |
|---|---|
| `TPL_T2_Unreal.uproject` | project file, engine association 5.8 |
| `EPIC_MCP_SOP.md` | how to start and check Epic's MCP server |
| `Content/ThirdParty/Fab_Free/` | where to put free Fab assets, with their licence notes |

This template uses Epic's plugin, not the `mcp-unreal` submodule. They are different servers with
different tools: Epic's listens on HTTP port 8000, `mcp-unreal` talks to its own plugin on TCP port
55557. See the skill `unreal-mcp` for the second one.

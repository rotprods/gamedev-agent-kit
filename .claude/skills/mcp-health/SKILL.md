---
name: mcp-health
description: Use when an MCP tool for Blender, Houdini, Unity, Unreal, Godot or DaVinci Resolve fails to connect or times out, and before a long job that changes a scene.
---

# Check the connection

Two things must run: the MCP server, which your client starts, and the plugin inside the editor, which
the user starts. Most failures are the second one.

```bash
python3 scripts/mcp_status.py                  # everything
python3 scripts/mcp_status.py blender godot    # exits 1 unless both are ready
```

An open port only shows that something is listening, and one program on 9876 cannot be both. Then call a tool that reads and changes nothing:

| Editor | Port | Call | Start the plugin |
|---|---|---|---|
| Blender | 9876 | `get_scene_info` | starts with Blender. If not: press N in the viewport, tab MCP for Blender, Start MCP Server |
| Houdini | 9876 | `get_scene_info` | the shelf tool of the plugin |
| Unreal (local) | 55557 | `get_actors_in_level` | starts with the editor when the plugin UnrealMCP is on |
| Unity (CoplayDev) | 8080 | `read_console` | Window, MCP for Unity |
| Unity (IvanMurzak) | varies | `rql-query` (`editor \| select isPlaying`) | Window, AI Game Developer |
| Godot | none | `get_godot_version` | nothing to start. Set `GODOT_PATH` |
| DaVinci Resolve | none | `resolve_control` (`get_version`) | Preferences, General, External scripting: Local |

Other ports that you may meet:

| Port | Who |
|---|---|
| 6400 | the bridge of CoplayDev inside Unity, when the client talks to it by stdio |
| 9876 | also blenderwright, another server for Blender. Use one or the other |
| 3000 | EngineWire, another server for Unreal, and many web projects |
| 8090, 8091 | a second listener of EngineWire, on by default in 0.6.0 |

blenderwright and EngineWire are not pinned here. Both ask for a token: a refusal can mean a wrong token and
not a closed port.

## If it fails

1. The tool is not in your list: the client did not start the server. Check its configuration and
   restart the client.
2. The tool is there and the port is closed: ask the user to open the editor and start the plugin.
3. The port is open and answers are strange: Blender and Houdini share port 9876, so one of them answers
   for both. The answer of `get_scene_info` tells you which: Houdini has `contexts` and `filepath`, Blender
   has `object_count`. Stop, and move one:
   - Houdini: in its Python shell, `import houdinimcp; houdinimcp.restart_server(port=9877)`. Start the MCP
     server with `--port 9877`.
   - Blender: change the port in the panel, and set `BLENDER_PORT` for the MCP server.

   Then look at both scenes for changes that went to the wrong one.
4. It worked and then stopped: a dialog may be open in the editor, or a script is compiling.

Do not continue a job on a connection that failed. Do not say that a change was made because the call
returned: read the scene again.

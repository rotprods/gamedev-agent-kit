# Bridges

A bridge says how to move work from one tool to another. Most are not finished software. Each README
starts with its real status:

| Status | Bridges |
|---|---|
| **Works** | `godot-blender` |
| **Partial**: a few data conversions work | `unity-blender`, `unity-unreal` |
| **Plan only**: lists the calls, does not make them | `img2threejs-blender`, `davinci-resolve-unity`, `unity-ivan-coplay`, `godot-unity` |
| **Stub**: every command reports that it is not implemented | `unreal-blender`, `houdini-bridge` |
| **Notes only** | the other nine |

`middleware/` is an experimental message protocol and TCP server. It routes messages between clients
that connect to it, but no MCP server in this repository does. It has no authentication and listens on
`127.0.0.1` unless you set `BRIDGE_HOST`.

`scripts/validate_all.py` checks that every tool named here exists in the pinned source.

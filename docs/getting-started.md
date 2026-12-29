# Connect your first program

You need Claude Code or another agent that speaks MCP, the game program, and
[uv](https://docs.astral.sh/uv/) or Node.js, as the table says.

Two things must run: the **server**, which your agent starts, and the **plugin** inside the program,
which you start. When something fails, it is almost always the second one.

| Program | Server for Claude Code | Inside the program |
|---|---|---|
| Blender | `claude mcp add blender uvx mcp-for-blender` | `uvx mcp-for-blender install-addon`, then switch the add-on on in Preferences |
| Godot | `claude mcp add godot -- npx @coding-solo/godot-mcp` | nothing |
| Unity (CoplayDev) | in Unity: Window, MCP for Unity, Configure All Detected Clients | Package Manager, Add from git URL: `https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#v10.4.0` |
| Unity (IvanMurzak) | `npx unity-mcp-cli setup-mcp claude-code ./MyProject --transport stdio` | `npx unity-mcp-cli install-plugin ./MyProject` |
| DaVinci Resolve Studio | `npx davinci-resolve-mcp setup` | Preferences, General, External scripting: Local |
| Unreal Engine | [upstream guide](https://github.com/flopperam/unreal-engine-mcp/blob/main/LOCAL_SETUP.md) | the C++ plugin UnrealMCP, compiled with your project |
| Houdini | [upstream guide](https://github.com/capoomgit/houdini-mcp#readme) | a Python package and a shelf button |

These commands come from the upstream pages at the pinned versions. We ran the server of Blender and the
command line tool for Unity as far as their help pages, not with the programs open.

## Check that it works

1. Open the program and a test project, not your real one.
2. Restart your agent, so that it sees the new server.
3. Ask for something that only reads:

> What objects are in my Blender scene? Do not change anything.

If you cloned this repository, `python3 scripts/mcp_status.py blender` says if the program is listening. The skill
[mcp-health](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/mcp-health/SKILL.md) explains
the usual failures to your agent.

## Give your agent the skill

The server gives the agent its tools. The skill tells it which one to use and what goes wrong:

```bash
git clone https://github.com/rotprods/gamedev-agent-kit.git
mkdir -p my-game/.claude/skills
cp -r gamedev-agent-kit/.claude/skills/blender-mcp my-game/.claude/skills/
```

## Before you let it work alone

- These servers run code on your computer with your permissions. Use git, and save first.
- Some tools of MCP for Blender cost money or send data. See
  [SECURITY.md](https://github.com/rotprods/gamedev-agent-kit/blob/main/SECURITY.md).
- Blender and Houdini both use port 9876. Change one of them if you use both.

# Epic's Unreal MCP plugin

The plugin is experimental and has **no authentication**. Keep it on `127.0.0.1`; anyone who can
reach the port can drive your editor.

1. Open `TPL_T2_Unreal.uproject`.
2. In **Edit > Plugins**, enable the Model Context Protocol plugin and its toolsets. Restart.
3. In **Edit > Editor Preferences > Model Context Protocol**, turn on the server.
4. Check that it is listening (an open editor does not mean the server is up):

```bash
python3 scripts/mcp_status.py epic-unreal
```

5. Connect your client to `http://127.0.0.1:8000/mcp`.
6. Start with read-only calls: list the toolsets and describe them before changing anything.

Menu names can move between engine versions while the plugin is experimental.

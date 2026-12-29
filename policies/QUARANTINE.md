# Before you run an MCP server

Every server in this repository is third-party code, and most can run arbitrary code inside an
editor on your computer. `scripts/policy_guard.py` therefore denies by default.

A server may run when all of these are true:

1. It has an entry in `mcp_allowlist.json` with `"runtime": "ALLOW"`.
2. You set `ALLOW_MCP_RUN=1` and `OPERATOR_CONFIRM=1` for that command.
3. It listens on `127.0.0.1` only.

```bash
ALLOW_MCP_RUN=1 OPERATOR_CONFIRM=1 python3 scripts/policy_guard.py mcp mcp-blender --action runtime
```

The guard only answers PASS or DENY. It does not start, stop or sandbox anything: an agent has to be
told to call it (see `AGENTS.md`), and nothing forces it to obey.

Save your work before connecting an agent, and use a copy of the project the first time.

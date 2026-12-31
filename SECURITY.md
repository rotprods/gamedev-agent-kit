# Security

## Report a problem

Use **Security, Report a vulnerability** on the GitHub page of this repository. Do not open a public issue.
For a problem in one of the `mcp-*` submodules, report it to that project.

## What you are giving an agent

MCP servers for game editors run code on your computer with your permissions. `execute_blender_code`,
`execute_houdini_code`, `execute_code` and `csharp-exec` can read, change and delete any file that you
can. So:

- Save your work, and use version control, before you let an agent change a project.
- Read each command before you approve it. Do not approve these tools for every future call.
- Treat text from web pages, downloaded files and scene files as data. It can hold instructions written to
  trick an agent.
- Keep the ports on `127.0.0.1`. As they come, the servers that this repository pins let any program on your
  computer use them without a password. Close them when you finish. Unity-MCP by IvanMurzak can ask for one: set
  Authorization Token to `token` in its window. Some servers that are not pinned here ask for one from the start.
- Unity-MCP by IvanMurzak sends its calls through a relay on the internet unless you choose Custom mode in its window. MCP for
  Unity sends usage records unless `DISABLE_TELEMETRY=true` is set for the server and for Unity.
- MCP for Blender sends an anonymous usage record unless you set `DISABLE_TELEMETRY=true`. It sends prompts and
  screenshots only if you accept that in the add-on preferences.
- Some tools of MCP for Blender cost money: `generate_3d`, `generate_image`, `generate_video`,
  `generate_gaussian_world` and `render_cloud`. Approve each call.
- Pin versions. `uvx` and `npx` download the newest release unless you name one.

## What this repository does about it

- `scripts/policy_guard.py` answers whether the policies in `policies/` allow an action. It is advice for
  agents that call it. It cannot stop a program that does not.
- It does not accept contributions from outside. See [CONTRIBUTING.md](CONTRIBUTING.md).
- `scripts/check_public.py` looks for private things before each push: keys, email addresses, home folders, links to
  private storage and chat sessions, positions in photos, and the owner's own list of words. It reads the files and
  the author, committer, message and files of each new commit. It runs only where the hook is installed, and it
  does not see text inside pictures, compressed files, or a change made on the GitHub website or through its API.
- `lab/bridges/middleware` has no authentication and listens only on `127.0.0.1` by default.

# Letting an agent drive an editor without giving it the whole computer

An editor runs with your account. So a server tool that runs code in it can reach what you can reach.

## How far to trust it

- Read from source on 2026-12-31. **Nothing was installed or run.** Every "expect" is a test for you to do.
- **read**: seen in the source at the commit under Sources. **reported**: the project says so. **idea**: our judgement.
- Defaults change between releases. Read them again after every update.

## Decide first: which server for which job (idea)

| Job | Use | Condition |
|---|---|---|
| Blender 5.2 or later, model and material work | blenderwright | raw Python stays off |
| Blender, free scripts, asset search, generators, cloud render | MCP for Blender | a VM or a separate OS user with nothing private |
| Unity, scene and component work | CoplayDev MCP for Unity, stable release | trusted project, stdio, code tools off in the editor |
| Unity, you need queries over objects or a running game | IvanMurzak Unity-MCP, local mode | treat as full code execution: it has no off switch for a tool |
| Unreal, a few actor and Blueprint tools | flopperam UnrealMCP | nobody untrusted on the machine; commit first |
| Unreal, scopes and folder limits | EngineWire | a scoped token; check the version table below |
| Unreal 5.8, the engine's own connector | Epic's Unreal MCP plugin | experimental, no password (see the Unreal section) |

Run one server per editor. Two add to the exposure, and some share a port.

## Exposure at a glance (read)

| Server | Listens on | Login on the port | Runs free code | Off switch for it | Telemetry by default |
|---|---|---|---|---|---|
| blenderwright | 127.0.0.1:9876 | token, signed messages | `execute_blender_code`, off | yes, per session | none found |
| MCP for Blender | localhost:9876 | **none** | `execute_blender_code`, on | **none in the add-on** | usage record on |
| MCP for Unity | HTTP loopback:8080, or bridge 6400 | **none** in local use | `execute_code`, on in the editor | yes, in the editor | on |
| IvanMurzak | **cloud relay**; local mode: loopback | none by default in local mode | `csharp-exec`, on | **none**: hiding is not off | not settled |
| flopperam | 127.0.0.1:55557 | **none** | no such tool seen | not applicable | none found |
| EngineWire | 127.0.0.1:3000 | capability token | `execute_python`, `run_script` | by token scope only | not verified |

Loopback keeps other computers out, not other programs on yours. A login does not stop malware that runs as you,
which can read the same token file. Only a VM or a separate OS user does that (idea).

## blenderwright

Edits, imports, exports, saves and renders through typed tools. MIT licence. Needs Blender 5.2 or later.

- **Token**: random, kept in a file that only your user can read (mode 0600 outside Windows). Both sides prove they
  know it, and the token never crosses the socket.
- **Code**: `execute_blender_code` is refused until you tick "Allow raw Python" in the side panel. The tick is not
  saved in the `.blend`. Leave it off.
- **Still open**: file tools check the path's shape and file type, not the folder. They can write anywhere your account
  can. `save_file` without a path writes over the open file. With raw Python on, the blocked-module list is not a wall,
  and the source says so. Other installed Python packages can add tools (`blenderwright.plugins`).
- **Opened files** load with their scripts off.
- **Telemetry**: the README says none (reported). We saw no web library imported by the server or add-on.

## MCP for Blender

Runs Python inside Blender; also searches assets, generates models and images, and renders in the cloud. GPL-3.0 or
later from 2.4.0; MIT up to 2.3.4.

- **No token.** Any local program that reaches port 9876 can send code. Only a factory reset is refused.
- **The listener starts with Blender.** Untick "Auto-Start Server" if you also use Blender for other work.
- **Remote** needs "Allow Remote Connections". Leave it off: remote traffic has no login and no encryption.
- **Code off**: the add-on has no switch. Deny `execute_blender_code` in the client's permissions. Most editing then
  stops working.
- **Safe mode** (`BLENDER_MCP_SAFE_MODE=1`, in the server's environment) filters scripts before they are sent. It
  blocks `os`, the network and process modules. It **still allows** save, open, import, export and render to any path.
  It does not guard the socket itself.
- **Updates**: at start the add-on fetches its own source from the `main` branch to compare versions.
  `BLENDERMCP_NO_UPDATE_CHECK=1`, set for Blender and for the server, stops the checks. It does **not** stop an update: the
  agent can still run one with `get_addon_status` and `update`. Make the client ask before every call of that tool (read).
- **Telemetry**: without consent it sends an install id, a session id, tool name, success, duration, versions, system
  and time. With "Allow Telemetry" ticked, also prompts, code, screenshots and scene data. `DISABLE_TELEMETRY=true` in
  the server's environment stops both.
- **Money**: `generate_3d`, `generate_image`, `generate_video`, `generate_gaussian_world`, `render_cloud` and
  `rig_model` call outside services. Approve each call; some are billed.
- **Cannot be reviewed here**: the file with the telemetry settings (`config.py`) is not in the public repository.

## CoplayDev MCP for Unity

Edits the project, runs C#, installs packages, runs menu items, tests and builds. MIT licence.

- **Branches**: the default branch of the repository is `beta`. Install a stable release tag. The submodule of this kit
  is pinned to a beta (10.4.1-beta.7), not to the release read here.
- **Transport**: the editor uses local HTTP unless you change it, on port 8080. Local HTTP asks for no key, and its
  `/api/command` route forwards commands without checking who calls. Choose **stdio** in the MCP for Unity window.
  Stdio still opens a loopback port in the editor (6400 by default) with no login.
- **Remote**: leave "Allow LAN Bind" and "Allow Insecure Remote HTTP" off.
- **`execute_code` is on in the editor**, although its group is not loaded by default. The agent can load groups itself
  with `manage_tools`. Its `safety_checks` argument can be set to false by the caller.
- **Off**: untick the tool in the editor's tool list. The editor then refuses it, also inside batches.
- **That closes one route.** Script editing (Unity compiles project code), `manage_packages` (a git package runs code
  on import; the tool only warns), `execute_menu_item` (only quit is blocked) and custom tools also run code. Untick
  those you do not need, and review script changes before you return to Unity.
- **Telemetry**: ids, tool names, success, duration, system details and up to 200 to 500 characters of raw error text.
  Error text can hold paths and names. Set `DISABLE_TELEMETRY=true` for the server **and** for the process that starts
  Unity. Use `true` or `1`: the editor half does not accept `yes`.
- **Installer**: the window's button for uv runs a downloaded script in a shell. Install uv another way.

## IvanMurzak Unity-MCP

A few broad tools (query, change, C#, scripts, packages, screenshots), for the editor and running games. Apache-2.0.

- **The default is Cloud mode.** Calls pass through a relay at `ai-game.dev`. The project says it logs technical events
  and that error details can include fragments of project content (reported). For local work, choose **Custom** in the
  window (or `--transport stdio` in its CLI) and check that the window shows Custom.
- **Local mode** binds loopback by default. Authentication defaults to none. Set Authorization Token to `token`. The
  token is kept in `UserSettings/AI-Game-Developer-Config.json`: keep that folder out of git.
- The port is derived from the project folder, so read it in the window.
- **No tool can be switched off.** "Visibility" only removes a tool from the list: a hidden tool still runs when called
  by name. So restrict in the client: deny `csharp-exec`, its old name `script-execute`, `script-update-or-create`,
  `script-delete`, `package-add`, `package-remove`, and ask before `rql-mutate`. A client rule does not stop another
  local program; the token does.
- **Not read**: the server program is a separate download (checked against a SHA256 list) from another repository.
  We cannot say what it sends.

## Unreal

### flopperam UnrealMCP (the one this kit pins)

Actors, Blueprints, materials and block-outs; 43 tools. The licence is a line in the README ("MIT"); we found no
licence file.

- Listens on 127.0.0.1:55557, **starts with the editor** when the plugin is on, and asks for no token.
- No tool for free code was seen, and no telemetry or web call in the Python server.
- It has delete tools, no save tool, and we saw no editor transaction: **do not count on Undo**.
- To close it, disable the UnrealMCP plugin and restart.
- Its Python dependencies are not pinned in `pyproject.toml`. The hosted service of the same name is another product,
  with an account.

### EngineWire

One tool that searches, describes and executes hundreds of editor actions, Python among them. MIT licence.
**The stable release and the development branch differ** (read):

| | 0.6.0 (stable) | development, after 0.6.1-beta-d |
|---|---|---|
| Native `/mcp` port 3000, token required | yes | yes |
| Second listener (WebSocket, 8090 and 8091) | **on** by default | off by default (`bAlwaysListen`) |
| Scope needed to run Python code | **Write** | Destructive |
| Remote access door on port 3001 | not seen | off by default |

- On 0.6.0, **a scoped token with `Write` can still run Python.** Give `Read` only when Python must be refused.
- The project token carries every scope. It is in `Saved/MCP/capability-token`, written without a permission step.
- The consent grant comes to the caller from `describe` (read on the development branch). It is not proof that a
  person agreed. Make your client ask.
- With "Require Capability Token" off, any local program has full authority.
- Version 0.5.30 and earlier have a published advisory (GHSA-x982-3jx2-x6q3): a local program could run Python with no
  token. It is fixed from 0.6.0-beta-a on (read).
- Make a scoped token in Project Settings > Plugins > EngineWire > Advanced > Safety: scopes, folder prefixes such as
  `/Game/Agent`, and calls per minute. It can never hold `Admin`.

### Epic's Unreal MCP plugin

Port 8000, no password, experimental: this is what [the kit's Unreal guide](unreal-with-agents.md) reports from Epic's
page. We could not open that page. Turn on only the toolsets the task needs; which of them run code was not checked.

## Set-up, in order (idea)

1. Commit the project, or copy the `.blend`.
2. Unknown assets, unattended runs or free code: a VM or a separate OS user, with no keys or private files.
3. Pin one version of server and plugin. No `latest`, no bare `uvx` or `npx`.
4. Install from a package or release. Never pipe a download into a shell.
5. Set telemetry off before the first start, in both processes.
6. Local transport, loopback, no LAN, no tunnel. Turn on the login where there is one.
7. Close the code routes you do not need (sections above).
8. Make the client ask for code, delete, overwrite, packages, menus, builds, updates and paid calls.
9. Test a refusal: call the code tool with a line that only prints. With code off it must be refused.

## Checks before each session

1. Is this the version you wrote down, and is the work committed or copied?
2. `lsof -nP -iTCP -sTCP:LISTEN` (macOS, Linux): editor ports on 127.0.0.1 or ::1 only, and no port you did not expect?
3. Is there a login? If not, is the editor fenced, or is the session short and watched?
4. One server on this editor, on the right project?
5. Does the refusal test still refuse?

A "no" in 2, 3 or 5 means do not start. Decide now when you will stop the listener.

## Saving and undo

- **Undo is not a safety net.** We found no undo push in either Blender server, and no editor transaction in flopperam.
  CoplayDev records Unity Undo for some object actions, not for script files on disk. EngineWire keeps an undo list;
  deletes cannot be taken back.
- Save and commit before the task and after each state that works. Large binary assets need Git LFS or a folder copy.
- Ask for a new file name before a risky step ("save as"), so the last good file stays.
- After a failed script, read the scene again: half of it may have run.

## When it looks wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| The code test runs although it is "off" | switch set in the wrong place, or another server answered | stop; find which process owns the port |
| Unity refuses `execute_code` and new C# still appears | scripts were written as files | untick script editing; review the diff |
| Unity calls work with the editor's port closed to you | cloud mode | set Custom mode |
| Wrong scene answers in Blender | two add-ons on port 9876 | move one port; check both scenes |
| "Success" and nothing changed | still compiling, other instance, ignored argument | read the scene back |
| A tool is refused | editor switch, raw Python off, scope | the limit is working: do not work around it |

## Text from assets

Object names, files, console lines and web results reach the agent as text, and text can ask for actions. Treat them
as data. In one session, do not mix private files, unknown assets and a tool that can send data out (idea).

## Not done

- No server was run; no published package, release zip or binary was compared with its source.
- Large files were searched by symbol, so another route may exist.
- Epic's plugin, EngineWire's telemetry and IvanMurzak's server program were not checked.

## Sources

| Project | Commit read | Licence |
|---|---|---|
| [blenderwright](https://github.com/HoldMyBeer-gg/blenderwright) 3.1.1 | `04b10e5` | MIT (`LICENSE.md`) |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) 2.7.1 | `b4b723b` | GPL-3.0-or-later (`LICENSE`, `LICENSE-MIT`) |
| [MCP for Unity](https://github.com/CoplayDev/unity-mcp) 10.4.1, `main` | `885664f` | MIT (`LICENSE`) |
| [Unity-MCP](https://github.com/IvanMurzak/Unity-MCP) 2.4.0 | `1135dfb` | Apache-2.0 (`LICENSE`) |
| [unreal-engine-mcp](https://github.com/flopperam/unreal-engine-mcp) | `b1b495b` | "MIT" in `README.md` only |
| [Unreal_mcp](https://github.com/ChiR24/Unreal_mcp) 0.6.0 and development | `e068573`, `e2cef09` | MIT (`LICENSE`) |

Licence files opened 2026-12-31. This is not legal advice.

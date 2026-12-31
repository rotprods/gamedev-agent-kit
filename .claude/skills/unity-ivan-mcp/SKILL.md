---
name: unity-ivan-mcp
description: Use when controlling Unity through IvanMurzak Unity-MCP (tools with hyphens, such as rql-query, rql-mutate or csharp-exec), when an old tool such as scene-create or gameobject-find is not found, setting up its CLI, or adding AI to a running Unity game.
---

# Unity MCP (IvanMurzak)

Tool names have hyphens. If yours have underscores, such as `manage_scene`, use the skill `unity-mcp`.

Since version 1.0 there is no tool for each action. Scenes, objects, assets, console, editor, profiler
and lighting go through one query language, RQL. This page is for version 2.4.

## Set up

```bash
npm install -g unity-mcp-cli
unity-mcp-cli install-plugin ./MyProject
unity-mcp-cli open ./MyProject
unity-mcp-cli setup-mcp claude-code ./MyProject --transport stdio
```

The plugin starts in **Cloud** mode, through a relay at ai-game.dev. To stay on this computer, set the connection to
**Custom** in Window, AI Game Developer, and use `--transport stdio`. Without both, ask the user first.
`unity-mcp-cli setup-skills claude-code ./MyProject` writes skills that match the installed version.
Prefer them to this page.

## Which tool

| Need | Tool |
|---|---|
| Read anything | `rql-query` |
| Change anything | `rql-mutate`, first with `dry_run` set to true |
| Find a source, a member or the arguments of a call | `rql-schema` |
| Run C# once, without a file | `csharp-exec` |
| See an object alone, from a chosen side | `screenshot-isolated` |
| Run tests | `tests-run` |
| Packages | `package-list`, `package-search`, `package-add`, `package-remove` |
| Asset Store packages that the user owns | `assetstore-library`, `assetstore-add` |

Some tools are installed but hidden: `screenshot-game-view`, `screenshot-scene-view`, `script-read`,
`script-update-or-create`. Call them by name, or show them with `tool-set-visibility`.

Hidden is not off: a hidden tool runs when it is called by name, and the server has no switch to turn one off. To block code
and deletions, deny `csharp-exec`, `script-update-or-create`, `script-delete`, `package-add` and `package-remove`
in the client.

## RQL that you need every day

```text
rql-query    editor | select isPlaying isPaused isCompiling
rql-query    console
rql-query    objects | where name == "Player" | select path name active
rql-query    objects | where name == "Player" | get components
rql-mutate   editor | call CreateGameObject({name: "Ground", primitive: "Plane"})
rql-mutate   objects | where name == "Player" | call AddComponent("Rigidbody")
rql-mutate   objects | where name == "Player" | set active = false
rql-mutate   editor | call SaveScenes()
```

These come from [the upstream list of tools](https://github.com/IvanMurzak/Unity-MCP/blob/main/docs/default-mcp-tools.md), which also has a table from each old tool
to its query. Do not guess the rest: ask `rql-schema`.

## Order of work

1. Ask the editor for `isPlaying` and `isCompiling`. Changes made in Play Mode are lost when it stops.
2. Query, change, then read the source `console`.
3. Take a screenshot and look at it.
4. `SaveScenes()`.

## Common mistakes

| Symptom | Cause |
|---|---|
| `scene-create`, `gameobject-find` or `console-get-logs` is not found | they were removed in 1.0: use RQL |
| A change touched too many objects | the `where` was too wide. Run it with `dry_run` first |
| A model file is not in the project | copy it under `Assets/`, then `editor` with `call RefreshAssets()` |
| The call hangs after a script edit | Unity is recompiling and the connection restarts. Wait and retry |

`csharp-exec` can do anything the editor can. Show the user the code before you run something that
deletes files.

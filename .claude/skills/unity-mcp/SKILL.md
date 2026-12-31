---
name: unity-mcp
description: Use when controlling the Unity Editor through CoplayDev MCP for Unity (tools named manage_scene, manage_gameobject, read_console), importing a model into Unity, or when a Unity tool such as run_tests or import_model_file is missing from the tool list.
---

# Unity MCP (CoplayDev)

Upstream ships its own guide, `upstream/mcp-unity/unity-mcp-skill/SKILL.md`. Read it for real work. This page
holds what you need first. If the tool names have hyphens, such as `rql-query`, you are on the
other server: use the skill `unity-ivan-mcp`.

## A tool is missing

Only the group `core` is on by default. Call `manage_tools` (`list_groups`), then `manage_tools`
(`activate`) with `group` set to one of these. If the tool still does not appear, your client did not
reload the list: ask the user to reconnect the server.

| Group | Tools |
|---|---|
| `asset_gen` | `import_model_file`, `import_model`, `generate_model`, `generate_image`, `generate_audio` |
| `testing` | `run_tests`, `get_test_job` |
| `vfx` | `manage_vfx`, `manage_shader`, `manage_texture` |
| `animation` | `manage_animation` |
| `ui` | `manage_ui` |
| `scripting_ext` | `manage_scriptable_object`, `execute_code` |
| `probuilder` | `manage_probuilder` |
| `profiling` | `manage_profiler` |
| `docs` | `unity_docs`, `unity_reflect` |

## Order of work

1. More than one editor open? `set_active_instance`.
2. Look before you change: `manage_scene` (`get_hierarchy`), `find_gameobjects`.
3. Change scripts with `create_script` or `script_apply_edits`. Both recompile by themselves.
4. Wait until compiling ends, then `read_console`. A new component does not exist until then.
5. Check the picture with `manage_camera` (`screenshot`).
6. Save with `manage_scene` (`save`).

Use `batch_execute` when you have many similar changes.

## Import a model

`import_model_file` takes a path on disk. `import_model` downloads from Sketchfab.

```json
{"source_path": "/abs/path/SK_Guard.fbx", "output_folder": "Assets/Characters", "animation_type": "humanoid"}
```

Use `humanoid` for people whose animations you want to share between characters, `generic` for the rest.
Then `manage_asset` (`get_info`) on the path it returns, and `read_console`.

| File | Remember |
|---|---|
| `.fbx` with a rig | pass `animation_type` as `generic` or `humanoid`, or you get no clips |
| `.glb` | needs the glTFast package (`com.unity.cloud.gltfast`) |
| `.gltf` or `.obj` with extra files | zip them and pass the `.zip` |

## Tools that run code

`execute_code` is on in the editor even when its group is not active. Untick it in the list of tools of the MCP for Unity
window if you do not want it. Script edits, `manage_packages` and `execute_menu_item` also run code. Prefer stdio to local
HTTP. Its port, 6400, still has no login.

## Common mistakes

| Symptom | Cause |
|---|---|
| Tests seem to finish at once | `run_tests` returns a `job_id`. Pass it to `get_test_job` with `wait_timeout`, in seconds |
| Some tests never ran | `run_tests` runs EditMode unless `mode` is PlayMode. Run both |
| Pink materials | shader of another render pipeline. Check whether the project uses URP, HDRP or Built-in |
| `_Color` has no effect | URP and HDRP use `_BaseColor` |
| Component type not found | scripts are still compiling, or do not compile |

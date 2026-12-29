# DaVinci Resolve and Unity

**Status: plan only. The connector builds a list of tool calls as Python dictionaries. It does not send them: your agent has to make the calls.**

| Method | Plan it returns |
|---|---|
| `unity_capture_to_resolve` | create a project, import the frames, build a timeline |
| `resolve_render_to_unity` | import a finished render into the project, with an optional material |
| `build_trailer_pipeline` | five stages from capture to delivery |

| Step | Tool | MCP server |
|---|---|---|
| Capture | `manage_camera` (`screenshot`, `screenshot_multiview`) | Unity (CoplayDev) |
| Import | `media_pool` (`safe_import_media`) | DaVinci Resolve |
| Edit | `media_pool` (`create_timeline_from_clips`) | DaVinci Resolve |
| Grade | `timeline_item_color` (`safe_set_cdl`) | DaVinci Resolve |
| Deliver | `render` (`prepare_delivery_job`) | DaVinci Resolve |

`manage_camera` takes stills. Record moving footage with Unity Recorder.

---
name: davinci-resolve-mcp
description: Use when importing footage, cutting, grading, adding titles or rendering in DaVinci Resolve through davinci-resolve-mcp, or when making a trailer from game captures.
---

# DaVinci Resolve MCP

There are 37 tools, and most take an `action`. The full guide is `upstream/mcp-davinci-resolve/docs/SKILL.md`,
and `upstream/mcp-davinci-resolve/docs/kernels` has one page per area. Read the page for your area first.

## Trailer from game captures

| Step | Call |
|---|---|
| 1. Connect | `resolve_control` (`get_version`). It may start Resolve and take a minute |
| 2. Project | `project_manager` (`create`) with `name` |
| 3. Frame rate | `project_settings` (`set_setting`) with `name` "timelineFrameRate" and `value`. Resolve locks it after the first timeline |
| 4. Import | `media_pool` (`safe_import_media`) with `paths`, or `media_pool` (`safe_import_sequence`) for numbered frames |
| 5. Cut | `media_pool` (`create_timeline_from_clips`) with `name` and `clip_infos` |
| 6. Check the cut | `timeline` (`detect_gaps_overlaps`), and look at a frame with `timeline_frame` |
| 7. Grade | `timeline_item_color` (`safe_set_cdl`) |
| 8. Choose a delivery | `render` (`list_delivery_targets`) |
| 9. Queue | `render` (`prepare_delivery_job`) with `target`, `target_dir` and `require_temp_target` false |
| 10. Render | `render` (`start`) with the `job_ids` you got, then `render` (`is_rendering`) until it is false |

Step 5 makes the edit. Each entry is one shot, in source frames. With `clip_ids` instead, whole clips are
joined end to end:

```json
{"name": "Trailer", "clip_infos": [
  {"clip_id": "<id from step 4>", "start_frame": 120, "end_frame": 191, "record_frame": 0},
  {"clip_id": "<id from step 4>", "start_frame": 0, "end_frame": 95, "record_frame": 72}
]}
```

## Guards that refuse real work

Some helpers only allow test names and temporary folders until you say otherwise:

| Helper | Refuses | To allow it |
|---|---|---|
| `project_manager` (`safe_project_create`) | names that do not start with `_mcp_` | use `project_manager` (`create`) |
| `render` (`prepare_delivery_job`) | folders outside the system temporary one | `require_temp_target` false |
| `render` (`safe_quick_export`) | the same, and it only simulates | also `allow_render` true |

Lift a guard only for a folder that the user chose.

## Rules

- Pass `dry_run` first when the action accepts it.
- Never write over the source footage. Render to a separate folder.
- The render queue may hold jobs from the user. Start yours by id.
- After a render, check that the file exists and that its length matches the timeline.

`templates/TPL_T4_trailer_resolve` has a folder layout and a checklist.

## Common mistakes

| Symptom | Cause |
|---|---|
| Cannot connect | in Preferences, General, set External scripting to Local |
| Cannot connect on the free edition | it needs the bridge explained in the full guide |
| A colour or Fusion action fails | open that page first: `resolve_control` (`open_page`) |
| Footage plays too fast or slow | the project frame rate differs from the capture |

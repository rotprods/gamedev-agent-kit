# Video post-production with DaVinci Resolve

| Stage | Tool | Actions |
|---|---|---|
| Connect | `resolve_control` | `launch`, `get_version` |
| Ingest | `media_pool` | `safe_import_media`, `safe_import_sequence` |
| Edit | `media_pool` | `create_timeline_from_clips` |
| Check the cut | `timeline` | `detect_gaps_overlaps` |
| Grade | `timeline_item_color` | `safe_set_cdl`, `safe_copy_grade` |
| Titles and effects | `fusion_comp` | `safe_add_tool`, `safe_connect_tools` |
| Deliver | `render` | `list_delivery_targets`, `prepare_delivery_job`, `start` |

Pass `dry_run` first to every action that accepts it. `prepare_delivery_job` only writes to a temporary folder
unless `require_temp_target` is false. The skill `davinci-resolve-mcp` has the details. Works with DaVinci Resolve Studio. The free edition needs the bridge
described in `upstream/mcp-davinci-resolve/docs/SKILL.md`.

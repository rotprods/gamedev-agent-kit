# DaVinci Resolve MCP — Audit & Integration

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

## Overview
**Repo**: [samuelgursky/davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp)
**Purpose**: Full MCP server for DaVinci Resolve Studio via Scripting API
**Type**: MCP Server (Python + FastMCP)
**Language**: Python 3.10+
**License**: MIT

## Server Modes

### Compound Server (37 tools, default)
| Tool | Description |
|---|---|
| `setup` | Server setup, config, health check |
| `resolve_control` | App control, page navigation |
| `layout_presets` | Workspace layout management |
| `render_presets` | Render preset management |
| `project_manager` | Project CRUD, open, close, list |
| `project_manager_folders` | Folder management |
| `project_manager_cloud` | Cloud project operations |
| `project_manager_database` | Database management |
| `project_settings` | Settings get/set |
| `render` | Render job setup, execution, status |
| `media_storage` | Volume management |
| `media_pool` | Ingest, organize, metadata |
| `folder` | Bin/folder structure |
| `media_pool_item` | Clip properties, metadata |
| `media_pool_item_markers` | Clip marker management |
| `media_analysis` | Visual analysis, transcription, batch jobs |
| `timeline_versioning` | Version snapshots |
| `edit_engine` | Advanced edit operations |
| `timeline` | Timeline CRUD, edit, multicam, conform |
| `timeline_markers` | Marker annotations, review |
| `timeline_ai` | AI-powered timeline tools |
| `timeline_item` | Item properties, transitions |
| `timeline_item_markers` | Item marker management |
| `timeline_item_fusion` | Fusion composition |
| `timeline_item_color` | Color grading, CDL, LUT, DRX |
| `timeline_item_takes` | Take management |
| `gallery` | Still management |
| `gallery_stills` | Still operations |
| `graph` | Node graph operations |
| `lut` | Find, install and remove LUT files |
| `timeline_frame` | A frame of the timeline as a picture |
| `knowledge` | Editing, colour and audio guidance |
| `color_group` | Color grouping |
| `fusion_comp` | Fusion composition construction |
| `fuse_plugin` | Fuse plugin authoring |
| `dctl` | DCTL authoring |
| `script_plugin` | Script plugin authoring |

### Granular Server (390 tools)
`--full` flag: one MCP tool per Resolve API method.

### Advanced Server (18 tools, offline)
`davinci-resolve-advanced-mcp`: works without Resolve running, operates on .drp/.drt/.drx files.
- `drp`: Project file operations
- `drt`: Timeline template operations
- `drx`: Grade codec operations
- `offline_ref`: Offline reference management
- `conform`: Conform/relink QC
- `color_trace`: Grade carry across re-conform
- `fusion`: Fusion composition authoring
- `audio_plan`, `fairlight`: Audio bus routing
- `audio`: Audio operations
- `project_read`, `project_db`: Project database operations
- `pipeline`: DB-as-truth pipeline
- `deliverable`: Deliverable QC/compliance
- `media`: Media front-end
- `editorial`: Editorial integrity/changelist
- `provenance`: Provenance/audit

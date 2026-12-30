# Changelog

## Unreleased

- `learnings/`: lessons from real work, one file each, with an index by topic and by program.
- `docs/guides/`: eight guides, from modelling an asset to splitting the work between agents.
- `docs/asset-graph.md`: what the catalogue of free assets has, its licences and how to ask it from an agent.
- `lab/room-kit`: a small game core in C++ without an engine, with its tests. Its Unreal plugin has never been compiled with
  the real engine.
- `scripts/validate_all.py` also checks the links to this repository on GitHub.
- `scripts/sync_docs.py` writes the indexes, the menu of guides and the numbers of the documents, and the checks fail if one is out of date.
- `scripts/install_local_ci_hook.sh` also writes the documents before each commit, and no longer says that it
  installed a hook when `core.hooksPath` makes git ignore it.
- `CONTRIBUTING.md` and `THIRD_PARTY_NOTICES.md` give the real folders of the submodules, in `upstream/`.
- `scripts/check_public.py` finds links to files that open without a password.

## 0.1.0 (2026-12-29)

First public version.

- 13 skills for Blender, Unity, Unreal Engine, Godot, Houdini, DaVinci Resolve, img2threejs and game assets.
- The plugin `real-place-modeler`: real places in Blender at real size, from open data and photos.
- A registry of 290 tools and scripts, read from the pinned source of eight projects.
- Starter projects, written pipelines and one working bridge.

Pinned upstream versions: MCP for Blender 2.7.1, MCP for Unity 10.4.0, Unity-MCP 2.4.0, img2threejs 2.6.1,
and the last commit of the others in December 2026.

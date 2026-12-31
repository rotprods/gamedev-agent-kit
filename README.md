# GameDev Agent Kit

Skills, checked tool lists and starter projects for using AI agents with Unity, Unreal Engine, Blender,
Houdini, Godot, DaVinci Resolve and img2threejs.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[En español](README.es.md)

An agent that works with a game engine often calls tools that do not exist, or misses the ones that
do. This repository pins eight open-source projects, reads the names of their <!-- auto:tool-count -->290<!-- /auto:tool-count -->
tools and scripts from the source, and fails its own tests if a document names one that is not there.

## What you get

| Part | State |
|---|---|
| [Skills](.claude/skills) for Claude Code and other agents | <!-- auto:skill-count -->28<!-- /auto:skill-count -->, ready to use |
| [Learnings](learnings/README.md) | <!-- auto:lesson-count -->105<!-- /auto:lesson-count --> lessons from real work, each with its evidence |
| [Real place modeler](plugins/real-place-modeler) | a plugin that models real places in Blender at 1:1: cities, large buildings and their rooms, natural places, and monuments |
| [Game studio](plugins/game-studio) | a plugin with seven workflows: run the project, polish the picture, photo to asset, streets, plants, sound and film |
| [Tool registry](docs/TOOL_REGISTRY.md) | generated from the pinned source, with file and line |
| [Starter projects](templates) | Godot, Unity, Unreal, Three.js and a trailer folder |
| [What you see, why, and what to do](docs/knowledge.md) | a graph of techniques, tools, risks and licences, each with its evidence. Your agent can search it |
| [Guides](docs/guides/README.md) | models, light, water, foliage, streets, people, sound, performance, licences and work with agents. Start with the [atlas of techniques](docs/guides/technique-atlas.md) or the [chains of work](docs/guides/chains-of-work.md) |
| [Sources, one by one](docs/sources/README.md) | the open source projects behind the guides: the graph of each one, what is worth taking with file and line, and what nobody has read yet |
| [Subagents](.claude/agents) | five definitions of agents that check work and do not change it: pictures, geometry, performance, play and sources. Nobody has run them in a project yet |
| [Pipelines](docs/pipelines/README.md) | 10 written guides that say which steps are manual |
| [Bridges](lab/bridges/README.md) | one works, two convert some data, the rest are plans or notes |
| [Room kit](lab/room-kit/README.md) | a small game core in C++ with its tests. Its Unreal plugin has never been compiled with the engine |
| [Graph](lab/graph/README.md) and [planner](lab/planner/README.md) | experimental |

The eight projects are submodules in `upstream/`. Everything experimental is in [`lab/`](lab/README.md).

It is not a server that controls every program at once. You connect the MCP servers that you need, and
the skills tell your agent how to use them.

## Model a real place

![Four renders of a temple in Madrid, made by an agent from open data](docs/images/real-place-draft.jpg)

```bash
claude plugin marketplace add rotprods/gamedev-agent-kit --sparse .claude-plugin plugins
```

```bash
claude plugin install real-place-modeler@gamedev-agent-kit
```

Keep `--sparse`: without it, Claude Code also downloads the eight projects in `upstream/` and can stop after 120 seconds.

Then ask: *Model the Temple of Debod in Madrid 1:1 in Blender, inside and outside.* The picture is a first
draft, without photos. There is also an [example with photos and its measures](docs/guides/real-place-example.md).

The plugin has three more skills, for [natural places](plugins/real-place-modeler/skills/model-natural-place/SKILL.md),
[monuments](plugins/real-place-modeler/skills/model-monument/SKILL.md) and
[buildings that you walk into](plugins/real-place-modeler/skills/model-real-building/SKILL.md). They were written from real work, and nobody has made a
second place with them yet. [How it works and how to get more from it](docs/real-places.md).

## Use the skills

Claude Code finds them by itself when you work inside this repository. To use them in your own project,
copy the ones you need:

```bash
git clone https://github.com/rotprods/gamedev-agent-kit.git
mkdir -p my-game/.claude/skills
cp -r gamedev-agent-kit/.claude/skills/blender-mcp my-game/.claude/skills/
```

Some skills point to scripts, templates or upstream guides in this repository. The rest of their
content works without it.

| Skill | For |
|---|---|
| [blender-mcp](.claude/skills/blender-mcp/SKILL.md) | modelling, materials and export |
| [houdini-mcp](.claude/skills/houdini-mcp/SKILL.md) | node networks, VEX and export |
| [godot-mcp](.claude/skills/godot-mcp/SKILL.md) | scenes, importing models, running and debugging |
| [unity-mcp](.claude/skills/unity-mcp/SKILL.md) | the CoplayDev server |
| [unity-ivan-mcp](.claude/skills/unity-ivan-mcp/SKILL.md) | the IvanMurzak server |
| [unreal-mcp](.claude/skills/unreal-mcp/SKILL.md) | the local Flopperam server |
| [davinci-resolve-mcp](.claude/skills/davinci-resolve-mcp/SKILL.md) | cutting, grading and rendering |
| [img2threejs-pipeline](.claude/skills/img2threejs-pipeline/SKILL.md) | image to Three.js, then to an engine |
| [mcp-health](.claude/skills/mcp-health/SKILL.md) | connections that fail |
| [game-asset-conventions](.claude/skills/game-asset-conventions/SKILL.md) | names, units, Git LFS, and checks of exported models and textures |
| [third-party-game-assets](.claude/skills/third-party-game-assets/SKILL.md) | licences of downloaded assets |
| [game-visual-qa](.claude/skills/game-visual-qa/SKILL.md) | checking that a scene looks right |
| [playtest-probe](.claude/skills/playtest-probe/SKILL.md) | testing that a game starts, responds and holds, without calling it fun |
| [make-a-game-person](.claude/skills/make-a-game-person/SKILL.md) | a human character: permission, licences, route, and checks of clothes and motion |
| [game-audio-check](.claude/skills/game-audio-check/SKILL.md) | checking a sound effect, a loop or a voice before you call it done |
| [search-game-knowledge](.claude/skills/search-game-knowledge/SKILL.md) | finding why something looks or runs wrong, and which technique, tool or licence fits |
| [check-prop-geometry](.claude/skills/check-prop-geometry/SKILL.md) | size, holes, loose pieces and open edges of an exported model |
| [model-real-place](plugins/real-place-modeler/skills/model-real-place/SKILL.md) | buildings, interiors and cities in Blender at 1:1, and natural rock from photos. It is also a [plugin](plugins/real-place-modeler) |
| [model-natural-place](plugins/real-place-modeler/skills/model-natural-place/SKILL.md) | beaches, wetlands, hills, cliffs and canyons with their plants and animals. In the same plugin |
| [model-monument](plugins/real-place-modeler/skills/model-monument/SKILL.md) | statues, castles, towers and ruins with their surroundings. In the same plugin |
| [model-real-building](plugins/real-place-modeler/skills/model-real-building/SKILL.md) | large buildings with rooms, shops and shopping centres, and the finish pass of an interior. In the same plugin |
| [run-game-studio](plugins/game-studio/skills/run-game-studio/SKILL.md) | the order of a whole game and which skill does each job. With the next six, it is a [plugin](plugins/game-studio) |
| [polish-game-visuals](plugins/game-studio/skills/polish-game-visuals/SKILL.md) | finding and repairing what makes a scene look flat or fake |
| [picture-to-game-asset](plugins/game-studio/skills/picture-to-game-asset/SKILL.md) | a photo into a model, built from parts or generated and cleaned |
| [build-city-block](plugins/game-studio/skills/build-city-block/SKILL.md) | a street or district with windows, traffic and people |
| [make-game-plants](plugins/game-studio/skills/make-game-plants/SKILL.md) | trees and grass that hold near and far |
| [make-game-audio](plugins/game-studio/skills/make-game-audio/SKILL.md) | effects, music and voice for a game |
| [make-first-person-film](plugins/game-studio/skills/make-first-person-film/SKILL.md) | one take in Blender by code |

On Windows, `model-real-place`, `model-natural-place`, `model-monument` and `model-real-building` in `.claude/skills` are symlinks
that need `git config core.symlinks true`. Without it, install the plugin or copy the folders that they point to.

## Learn from what went wrong

The last lessons. [All of them, by topic and by program](learnings/README.md).
<!-- auto:latest-lessons -->
- [A pose shorter than a frame may never be drawn](learnings/animation/latch-short-poses.md)
- [Test a viewer by changing its state, not only with still pictures](learnings/checking/change-the-state-of-a-viewer-in-its-tests.md)
- [Check a guide against its source, not against the notes about it](learnings/checking/check-a-guide-against-its-source-not-its-notes.md)
- [Check between the angles that a thing was made for](learnings/checking/check-between-the-angles-that-a-thing-was-made-for.md)
- [Compare each version with the photo and with the version before](learnings/checking/compare-each-version-with-the-last-one-too.md)
<!-- /auto:latest-lessons -->

## Find a free asset

[gamedev-assetgraph](docs/asset-graph.md) is another repository of ours: 114 free assets with their licence,
size and use, in a graph that you can [open in the browser](https://rotprods.github.io/gamedev-assetgraph/)
or ask from your agent.

## Connect a server

Each server also needs its plugin inside the editor: see
[Connect your first program](docs/getting-started.md).

| Program | Upstream | Tools | Claude Code |
|---|---|---|---|
| Blender | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | 19 | `claude mcp add blender uvx mcp-for-blender` |
| Godot | [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp) | 14 | `claude mcp add godot -- npx @coding-solo/godot-mcp` |
| Unity | [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp) | 50 | in Unity: Window, MCP for Unity |
| Unity | [IvanMurzak/Unity-MCP](https://github.com/IvanMurzak/Unity-MCP) | 26 | `npx unity-mcp-cli install-plugin ./MyProject`, then see [the skill](.claude/skills/unity-ivan-mcp/SKILL.md) |
| Unreal | [flopperam/unreal-engine-mcp](https://github.com/flopperam/unreal-engine-mcp) | 43 | see upstream |
| Houdini | [capoomgit/houdini-mcp](https://github.com/capoomgit/houdini-mcp) | 25 | see upstream |
| DaVinci Resolve | [samuelgursky/davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp) | 37 | `npx davinci-resolve-mcp setup` |
| img2threejs | [img2threejs/img2threejs](https://github.com/img2threejs/img2threejs) | 76 scripts | not a server |

These servers let an agent run code on your computer with your permissions. Read
[SECURITY.md](SECURITY.md) first.

Check what is running:

```bash
python3 scripts/mcp_status.py
```

## Work on this repository

```bash
git clone --recurse-submodules https://github.com/rotprods/gamedev-agent-kit.git
cd gamedev-agent-kit
uv sync --all-extras --dev
bash scripts/ci_local.sh
```

You can read, copy and use everything here under the MIT licence. Contributions from outside are not accepted:
fork it if you want to change it.

How the owner and their agents work is in [CONTRIBUTING.md](CONTRIBUTING.md). See also [what is missing](ROADMAP.md). The checks look at names, files,
graphs and Python code. They do not open the game programs.

## Licence

MIT for the code in this repository. The submodules and some assets have their own licences: see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This project is not affiliated with Unity, Epic Games,
the Blender Foundation, SideFX, the Godot Foundation or Blackmagic Design.

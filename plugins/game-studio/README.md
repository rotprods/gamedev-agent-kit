# Game studio

A plugin for Claude Code with seven workflows for making a game with agents. Say what you want:

> Make this street look real without going over 16 ms.

## Install

```bash
claude plugin marketplace add rotprods/gamedev-agent-kit --sparse .claude-plugin plugins
```

```bash
claude plugin install game-studio@gamedev-agent-kit
```

## What is inside

| Skill | What it does |
|---|---|
| [run-game-studio](skills/run-game-studio/SKILL.md) | the order of a whole game, and which skill does each job |
| [polish-game-visuals](skills/polish-game-visuals/SKILL.md) | finds and repairs the faults that the player sees most |
| [picture-to-game-asset](skills/picture-to-game-asset/SKILL.md) | a photo into a model, built from parts or generated and cleaned |
| [build-city-block](skills/build-city-block/SKILL.md) | a street that holds at eye level, with windows, traffic and people |
| [make-game-plants](skills/make-game-plants/SKILL.md) | trees and grass that hold near and far |
| [make-game-audio](skills/make-game-audio/SKILL.md) | effects, music and voice, from the event table to the game |
| [make-first-person-film](skills/make-first-person-film/SKILL.md) | one take in Blender by code |

Some steps name skills with checking programs, such as `check-prop-geometry`. Those are in
[the kit](https://github.com/rotprods/gamedev-agent-kit): copy them from `.claude/skills`.

## How far to trust it

The methods come from projects of other people, read at the source, and from a few tests of ours. Each skill ends with what we did not try. Two were
compared with agents without them, `build-city-block` and `make-game-plants`: on a short street they won nothing but cleaner geometry, so
[what everybody knew was taken out](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/working-with-agents/try-the-task-without-the-skill-first.md). The other five have not been compared.

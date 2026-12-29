# Contributing

## Set up

You need Python 3.11 or later, [uv](https://docs.astral.sh/uv/) and git.

```bash
git clone --recurse-submodules https://github.com/rotprods/gamedev-agent-kit.git
cd gamedev-agent-kit
uv sync --all-extras --dev
bash scripts/ci_local.sh
```

The last command runs every check. To run it by itself before each push:

```bash
bash scripts/install_local_ci_hook.sh
```

## Add or change a skill

1. Make `.claude/skills/<name>/SKILL.md`. The frontmatter has `name`, equal to the folder, and
   `description`, which starts with "Use when" and says when the skill applies, not what it does.
2. Write tool names in backticks, and actions as `` `tool` (`action`) ``. The validator checks both.
3. Try it: give an agent a task with the skill and without it, and write in the pull request what changed.
4. Say which parts you ran in the real program, and which version it was.

## Update a submodule

1. Read the changes upstream, and check that the licence is still the same.
   Blender MCP changed from MIT to GPL-3.0 with version 2. A link to it is fine. Do not copy its code here.
2. Update it:

```bash
git -C mcp-godot fetch origin
git -C mcp-godot checkout <commit>
python3 scripts/extract_tools.py
python3 scripts/validate_all.py --strict
```

3. The validator lists every document that names a tool that is gone. Fix them in the same pull request.

## Finish a bridge

Pick one from `lab/bridges/README.md`. It counts as working when a command moves a real file or changes a
real scene, and a test or a log shows it. Update its status in the README of the bridge, in
`lab/bridges/README.md` and in `lab/graph/graph_complete.json`.

## Pull requests

One topic each, with a conventional commit title such as `fix(godot): import before running the scene`.
Say what you tested and what you could not test.

Do not add files that you may not share. For assets, follow the skill `third-party-game-assets`.

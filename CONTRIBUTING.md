# Contributing

**This repository does not accept contributions from outside.** You can read it, copy it, fork it and use it
under the [MIT licence](LICENSE), without asking. Pull requests and issues from other people are not reviewed. To
report a security problem, see [SECURITY.md](SECURITY.md).

The rest of this page is for the owner and for the agents that work for the owner.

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

Do this in each new copy, and again when that script changes.

## Keep private things out

This repository is public, and a pushed branch is public at once, also without a pull request. Deleting it
later does not take it back. What is private goes to a private repository or to private storage, never here.

- Names of clients, unpublished projects, private repositories and people do not go in files, branch names,
  commit messages or pull requests.
- Commit with a `noreply` address: `git config user.email`. GitHub shows yours in **Settings, Emails**.
- Do not put links to chat sessions in commit messages. Some agents add one by themselves.
- Take the position out of photos before you add them.

`scripts/check_public.py` looks for these things in the files and in each commit that you push, also in files that a later
commit deleted. It cannot know your names, so give it a list, outside this repository, with one on each line:

```bash
mkdir -p ~/.config/gamedev-agent-kit
nano ~/.config/gamedev-agent-kit/private-words.txt
```

You can also name another file in `KIT_PRIVATE_WORDS_FILE`, or put the words in `KIT_PRIVATE_WORDS` with commas between them. Do not add
the list here, not even encrypted or as hashes. Without a list the check warns and goes on.

If it finds something in a commit that you have not pushed, make the commit again without it. If the commit
is already pushed, stop and tell the owner. Do not push with `--no-verify`.

## Add or change a skill

1. Make `.claude/skills/<name>/SKILL.md`. The frontmatter has `name`, equal to the folder, and
   `description`, which starts with "Use when" and says when the skill applies, not what it does.
2. Write tool names in backticks, and actions as `` `tool` (`action`) ``. The validator checks both.
3. Try it: give an agent a task with the skill and without it, and write in the pull request what changed.
4. Say which parts you ran in the real program, and which version it was.

## Add a lesson

1. Look for it in `learnings/README.md`. If it is there, improve its evidence instead of adding another one.
2. Copy `learnings/TEMPLATE.md` to `learnings/<topic>/<name>.md`. Use a topic that exists if one fits.
3. Write one thing that happened to you, with the number that you measured. If you only read about it, the
   evidence is `cited` and needs a link. An idea that nobody has tried is not a lesson.
4. Take out names of clients, projects and people, photos that are not yours, and links to private files.
5. Run `python3 scripts/sync_docs.py` and add a line to `CHANGELOG.md`.

An agent may prepare lessons from its own sessions. A person reads each one before the push: this repository
is public, so a pushed branch is already published.

## Add a guide

A guide says in which order to do one kind of work. Put it in `docs/guides/<name>.md`, with one heading of
the first level, and run `python3 scripts/sync_docs.py`: it adds the page to the menu. Say what you
measured, what is only advice, and what you have not run. Name your sources in `docs/guides/README.md`, and
write it in your own words.

Pages in `docs/` become a website, so link from them to other folders with the full GitHub address.

## Update a submodule

1. Read the changes upstream, and check that the licence is still the same.
   Blender MCP changed from MIT to GPL-3.0 with version 2. A link to it is fine. Do not copy its code here.
2. Update it:

```bash
git -C upstream/mcp-godot fetch origin
git -C upstream/mcp-godot checkout <commit>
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

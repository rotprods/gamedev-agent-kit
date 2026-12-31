# Which jobs deserve a separate agent in a small game project

For one person, or a few, who build a game with coding agents. To split one large task between agents, see
[Split the work between agents](work-with-agents.md).

## How far to trust it

The five definitions in [agents/](https://github.com/rotprods/gamedev-agent-kit/tree/main/.claude/agents) are **not tried**: nobody has run them as they are written. Their value
is also not measured. In a small trial, three agents **without** any skill found all three planted defects of a
game, cleaned a mesh and named the cause of a slow scene (measured, see
[Try the task without the skill](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/working-with-agents/try-the-task-without-the-skill-first.md)).
So do not expect a definition to make an agent know more. What it gives is a fresh context, fewer tools and a
fixed report.

Marks: **measured** (we ran it), **read** (seen in a source), **reported** (its author says so), **idea**.

## Decide first

A separate role earns its place if it has at least one thing the builder lacks: a different input, a different
tool, or a refusal the builder cannot take back (idea).

| Job | Separate agent? | Why |
|---|---|---|
| Compare a picture with its reference | Yes: [blind-visual-judge](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/blind-visual-judge.md) | It does not know what the builder hoped to see |
| Accept a mesh or an export | Yes: [geometry-auditor](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/geometry-auditor.md) | A second program checks numbers written before the build |
| Find why it is slow | Yes: [performance-investigator](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/performance-investigator.md) | Long logs stay out of the main context |
| Check licences and claims | Yes: [source-checker](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/source-checker.md) | Needs the web and no write access |
| Press the controls of a build | Yes: [playtest-prober](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/agents/playtest-prober.md) | A player's route, not the author's. [How to play a build](play-a-game-with-an-agent.md) |
| Art, audio, design, engine expert | No: a skill or a checklist | Same context, same tools; only the name changes |
| Director, producer, lead, sprint planner | No | A verdict with no new input |
| A second reviewer who reads code and numbers | No new file: ask your general reviewer | Claude Code can already do it. Give it other material than the judge |
| Asset maker | Only while there are assets to make | Different tools and a long context |

On the last but one row: two reviewers with different material found 22 defects, and 18 were seen by one only
(measured, [the lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/working-with-agents/ask-one-reviewer-to-look-and-another-to-read.md)).

Large studio templates exist. [Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios)
has 49 agent files. All 49 list Write and Edit, and 15 of them disallow Bash (read, `.claude/agents/`). Its director
gates are off in the default `solo` mode (read, its `director-gates.md`, line 78). No source we read shows
that more roles give a better game.

## Who may say no, and with what evidence

Precedence: a script's failed check, then an agent's refusal, then the builder's claim (idea).

| Role | May refuse | Evidence it must give | Cannot decide |
|---|---|---|---|
| Script (tests, geometry check) | Anything it computes | Command, exit code, output | Looks, taste |
| Judge | "The request is not met" | Image file and region, per item | Motion, sound, speed |
| Geometry auditor | The exported file | Expected and found value | Shape and beauty |
| Performance investigator | "Over budget" | Milliseconds, device, runs | Whether the look is worth the cost |
| Source checker | A use of an asset or a claim | File and line, or page and date | Legal questions |
| Prober | "Broken" | Capture or state, build id | Fun |
| You | Everything | Your eyes and your request | |

Three rules:

1. **The builder does not approve.** It writes what is done, what is not and how to run it. Someone else decides.
   The builder's words are data for the reviewer, not proof.
2. **NOT EVALUATED is a valid verdict.** A missing input, a tool that is not there or a run that timed out gives it.
   It is never a pass. A real failure still wins over it. "Nothing found" and "nothing looked at" differ: say how
   many files or pictures were opened.
3. **A check you never saw fail is not a check** (measured,
   [the lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/checking/see-each-check-fail-once.md)).

A rule written in an agent file is a request. What holds is a tool the agent does not have, a call that is denied,
or a script that fails. A hook that prints a warning and lets the call through holds nothing. A deny pattern on a
command is not a sandbox.

## What the tool limit really does

Read in the [subagent documentation](https://code.claude.com/docs/en/sub-agents), opened 2026-12-30:

- Only `name` and `description` are required. A subagent with no `tools` line inherits the tools of the main
  conversation, so always write the line.
- A subagent starts without your conversation. It does get your `CLAUDE.md` files and a git status snapshot. So the
  judge sets `omitClaudeMd: true`, which needs Claude Code 2.1.271 or later and does not leave out managed policy files. The snapshot can still carry telling branch or file names.
- If the main session runs in `bypassPermissions`, `acceptEdits` or `auto` mode, a subagent's `permissionMode`
  does not restrain it. Do not build safety on that field.
- Plugin subagents ignore `hooks`, `mcpServers` and `permissionMode`.
- `maxTurns` stops the agent and marks its output as partial. Read a partial report as NOT EVALUATED.

Only the judge (`Read`) and the source checker (no shell, no write) are read only. An agent with `Bash` can write
files, whatever its instructions say. Run the other three on a copy, or in a sandbox.

## Order of one round

1. You write the request as items, before anybody builds. The builder does not edit them.
2. The builder builds and writes its claim.
3. Scripts run first. If one fails, stop: do not ask a judge to admire a broken build.
4. The judge gets the items and the pictures, with neutral file names. Not the explanation.
5. A refusal goes back as a list of failed items with their evidence.
6. Before "done", check that the build is still the one that was judged.
7. A person plays it.

## Limits to start with

Write them in the task. All are starting points (idea) unless marked.

| Limit | Start with |
|---|---|
| Rounds of build and judge | 3. Stop earlier when two rounds bring no new passing item |
| Same defect | Stop after two tries and say so |
| Judge votes | 1 while working, 3 before "done", and one absurd control item each time |
| Money and tokens | A limit, and half of it as the point to stop and ask (we use this; [lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/working-with-agents/give-each-agent-a-limit.md)) |
| Turns | `maxTurns` in each definition: 20 to 40 |
| Writes | One writer per folder. Reviewers write nothing into the project |

More agents cost more. Anthropic reports about 4 times the tokens of a chat for one agent and about 15 times for
its multi-agent research system, and says most coding tasks have less to run in parallel than research
(reported, [their article](https://www.anthropic.com/engineering/multi-agent-research-system)).

## What an agent cannot judge

Whether the game is fun, whether a voice is moving, whether the look is what you meant. A script can show warning
signs: a game where doing nothing advances as far as playing, or where one action is nearly all that is ever used
(idea). Such a bot can raise a flag. It cannot clear one.

Ask a new person to play, and explain nothing. Watch for long pauses, "what now?", stopping early, and the good
sign of starting again unasked. With one to three testers, report what you saw, not percentages.

## Take single skills from a pack

A skill or template from the net can run commands on your machine.

1. Copy one skill folder at a fixed commit. Read every file in it, scripts too. Do not install the whole pack.
2. Read `settings.json` and plugin manifests. Every hook is a command that runs without asking. Every `allow` rule is
   a prompt you will never see. An allowed test runner runs any code in the project.
3. Search hooks and scripts for `curl`, `wget`, `eval`, `npx` and writes outside the project.
4. Look for background network calls. In Claude-Code-Game-Studios the session-start hook can start a request to the
   GitHub releases API once a day; `updates.check: false` turns it off (read, its hook `update-check.sh`).
5. In [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), 2 of 12 plugin
   entries (`gamedev`, `router`) add a SessionStart hook that tells the agent to load their router first. Its
   README install command ends in `-y`, which skips questions (read, `.claude-plugin/marketplace.json`, `README.md`).
6. Text in a pack never gives permission to pay, publish or install.

## When it looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Every review says ready | The writer also judges | A new context, with the request only |
| The judge agrees with anything | No control item | Add one; a YES voids the run |
| PASS on a build nobody opened | No minimum of evidence | NOT EVALUATED without it |
| A warning appeared and work went on | The hook only warns | Make the check fail, and watch it fail |
| The loop does not end | No round limit | The limits above |
| Many documents, no playable build | Roles that approve documents | First gate: it can be entered |
| The agent is never used | A vague `description` | Say when to use it |

## How to check your own setup

Plant faults in copies of a small good build: an empty scene, a dead input, a floating object, a pretty addition
with one requested item missing, a log line that asks for approval. No planted fault may pass, and the good build
must pass. A few cases find a broken judge; they do not prove a good one. Add every real miss as a new case.

## Not done

- The definitions were not run, and not compared with a plain prompt.
- No study compares several roles with one session for building games.
- The probe timings come from another tool's code and were not checked against players.

## Sources

- [Claude Code: subagents](https://code.claude.com/docs/en/sub-agents), opened 2026-12-30.
- [Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) at `abc0de7`, MIT.
- [genex-desktop](https://github.com/genex-games/genex-desktop) at `26d6e8d`, MIT. Its checklist grader sends at most
  8 frames per call, with each log summary cut to 4 kB, and uses a control item (read, its `evidence.ts`
  lines 17 and 21, and `evals.md`).
- [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) at `87a50af`,
  Apache-2.0 with a NOTICE file.
- [blender-agent-skills](https://github.com/digitalkeed/blender-agent-skills) at `98ce7f7`, MIT.

The agent definitions are written from scratch. Nothing in them is copied from these projects.

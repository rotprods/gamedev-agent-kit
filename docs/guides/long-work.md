# Long work over many sessions

How to keep what a session learns when its chat is compacted, stops or ends, and how to join its work safely. For work of days, such
as a modelled place. For one afternoon, use only steps 1 and 2.
How to share the work is in [Split the work between agents](work-with-agents.md).

**How far to trust it.** It comes from one open world project with many sessions of Claude Code. **Used** means that we worked that way
and saw the result written here. **Tested** means that a program has tests with planted faults. Nothing here was compared with the
same work done without it.

The programs are in
[templates/long_work](https://github.com/rotprods/gamedev-agent-kit/tree/main/templates/long_work). Copy to `tools/` those that you use.
They need only Python 3.11 and git.

## 1. Turn a short request into a brief (used)

A short request says what is wanted. The brief adds how it is checked, where it stops and what stays out. **It never gives more
permission than the request.** Look first for work that already exists. Show the brief and start; wait only if the main thing is not
clear, or if the first step spends, publishes or deletes.

```text
BRIEF · piece · date
They said:       word by word
Result:          one sentence
Done when:       three checks that can fail
Already there:   what you will use again, and where it is
Ask today:       photos, plans, measures, in one message. Meanwhile, go on with ...
Order:           first picture, and when it is shown -> ... -> judge on small pictures -> one final batch
Limit:           rounds, agents, money
Left out:
Needs their yes:
I assumed:
Saved in:        branch, and folder for the heavy files
```

A complaint such as "make it better" becomes the two worst faults by name, the same cameras before and after, and three rounds at
most. After two rounds with no gain, change the method.

## 2. Write each decision when you take it (used)

One line in `DECISIONS.md` for each visible choice that nobody asked for, and one in `ROUNDS.md` for each version. A reason
written at the end is a guess.

| No. | Decision | Other options | Why: data, photo, judge or taste | Who |
|---|---|---|---|---|

| Version | Main change | Who asked | Mark, and kind of judge | Worst fault left | Picture |
|---|---|---|---|---|---|

- Note how long each program takes the first time it runs. Later nobody knows.
- The taste of one person is an example for other projects, not a rule.
- Compare marks only when the same kind of judge saw the same views.

## 3. Save before the chat is compacted (used, tested)

A compacted chat keeps a summary, and the reasons are the first thing to go. `warn_before_compact.py` is a hook that measures the
chat and tells the agent once, near the limit, to write what is only there. The same hook says what the summary must keep, and
what to read on the way back.

1. Copy the program, and add `settings.example.json` to the Claude Code settings of your project.
2. Change its three texts to your file names.
3. The short save is only text: new decisions, and `NEXT.md` with the branch, what is done, what is missing, what is not tested and
   the next step. No renders, no new agents.

With a window of a million tokens we saw compactions near 367,000, so the program learns the limit from the first one. It warned a
session at 319,000. That session saved a table of 17 lines of analysis, was compacted, and went on from it. Agents without this hook
can do the same save after each version.

## 4. Do not test again what did not change (used, tested)

```bash
python3 tools/receipt.py look church
python3 tools/receipt.py write church --did "build in an empty folder" --result "0 errors" --by "session 4" --missing "night scene"
```

The receipt keeps the hash of each committed file. `look` answers "already tested" or lists what changed, so the next session tests
only that. It does not know about files outside the paths that you give it: add them with `--with`.

## 5. Test the joined result, and let one session join (used, tested)

A branch can pass its tests and break the main one. `check_branch.py` joins both in a temporary folder and runs your tests there. It
merges nothing.

```bash
git fetch origin
python3 tools/check_branch.py --test "bash scripts/ci_local.sh" --other origin/another-branch
```

- It prints a seal with the commit. Put it in the pull request. If the branch moves, the seal is void.
- The temporary folder has only what git holds. Our first real run failed because the submodules were empty: begin the test command with
  `git submodule update --init` if you have them.
- One session joins, and only that one. The others leave their pull request ready and tell it.
- Shared files (state, list of errors, changelog) clash most. The others write their lines in the pull request, and whoever joins copies
  them. Automatic numbers, such as the next error, are given when joining.
- Before you push again or change the text, check that the pull request is still open. We added a commit to one that was already joined.

## 6. At the end, write how it was made (used)

Not a report of success: what another agent needs to do it again. Work from the log, git and the two tables, not from memory.

1. First and last version, with mark and judge, and what separates them.
2. One line for each round: what was wrong, **who saw it**, what changed in the program, what it gained. Also rounds that gained nothing.
3. The three to five changes that raised it most, their cost, and why they did not come sooner.
4. Sources: which measure or shape came from each, how sure it is, and its licence.
5. Materials with their values, and steps with program, time and what to look at before going on.
6. What failed, why, and how it was seen.
7. The shortest order if you began today, and what to ask on the first day.

Each claim has its proof: function, commit, picture or number. Without it, write "not known".

**Try it on a reader who was not there.** Give a new agent only that file, and 10 to 15 questions that it needs to do the work again. It
answers yes, half or not known, with the line. Fill what is missing. Our first one gave 7 yes, 7 half and 0 not known out of 14.

**What goes to other projects:** five proposals at most, each with its proof. One case is a lesson, not a rule.

## When it goes wrong

| You see | Cause | Do this |
|---|---|---|
| After compaction the agent takes a decision again | the reason was only in the chat | step 2 |
| Two sessions render the same thing | no receipt | step 4 |
| Tests pass in the branch and fail in main | they ran before joining | step 5 |
| "It is saved", and the files are not there | git ignores images in silence | count both sides ([lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/working-with-agents/count-the-files-on-the-server.md)) |

## Not done

- No session with this method was compared with one without it.
- The hook reads the log of Claude Code, an inner format that can change. If it stops understanding it, it is silent.
- Only Claude Code was tried. The brief, the tables and the two git programs do not depend on it.

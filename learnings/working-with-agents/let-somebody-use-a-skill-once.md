---
title: Let somebody use a skill once before you call it reviewed
programs: Claude Code, Blender 5.0.1 (module bpy)
evidence: measured
date: 2026-12-31
status: active
---

# Let somebody use a skill once before you call it reviewed

## What happened

One agent read seven skills and compared them with their guides. It found 16 things to correct. On the same evening another agent, which
had not written them either, used four of the seven to make a street of 40 m, a tree and some sounds. It wrote one row each time that a skill
mattered:

| Verdict | Rows |
|---|---|
| Helped | 16 |
| Would have done it anyway | 5 |
| Unclear: had to guess | 10 |
| Missing | 7 |
| Wrong | 1 |

The two lists hardly touch. The reader found claims that did not agree with their source. The user found what no source says: which
program to run, what to do without a photo, and a check that preferred the bad tree. It took 13 minutes and 191,000 tokens.

## Why

A reader asks if each line is true. Only somebody with a job to do reaches the place where a line should be and is not.

## How to avoid it

1. Give a small real job to an agent that has not seen the skill being written. Set a limit of time.
2. Ask for one row for each use: the line, and *helped*, *obvious*, *unclear*, *missing* or *wrong*. Ask it to be hard and not to invent.
3. Look at the pictures and the numbers yourself before you change a line.
4. Correct the unclear and missing rows first. Think about taking out the obvious ones.

One use does not show that the skill makes the work better. For that, compare with an agent without it.

## How to notice it

Everybody has read the skill, and nobody can show what was made with it.

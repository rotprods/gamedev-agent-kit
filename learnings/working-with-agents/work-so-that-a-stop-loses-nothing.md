---
title: Work so that a sudden stop loses nothing
programs: Claude Code
evidence: observed
date: 2026-12-28
status: active
---

# Work so that a sudden stop loses nothing

## What happened

An agent that was making a car stopped before it wrote its report.

In another project, usage limits stopped the agents at least four times, and the machine restarted twice.
Nothing was lost, because each agent wrote in its own folder after each step.

## Why

A report written at the end does not exist if there is no end.

## How to avoid it

1. Ask for the report after each round, in a file: what was done, the worst problem that is left and what
   was not checked.
2. Give each agent its own folder.
3. Before you start an agent again, look at what it left.
4. Do not run more agents at once than you can check.

## How to notice it

The only copy of a result is in a chat message.

---
title: Give each agent enough work to pay for its start
programs: Claude Code
evidence: measured
date: 2026-12-31
status: active
---

# Give each agent enough work to pay for its start

## What happened

On one computer, a general-purpose subagent started with about 82,000 tokens, and two subagents with their
own short definition with 20,700 to 28,000. The fixed start of subagents was 12 % of the cost of six chats. In another job,
one agent per model used 136,000 tokens for each species of animal. With several species for one agent, each
one cost about 50,000.

## Why

Each agent loads its instructions and tools, and reads the project, before it does anything. A small task
pays all of that for little work.

## How to avoid it

1. Measure what each type of agent holds before its first action.
2. Define narrow agents with only the tools that they need.
3. Start few agents, and give each one several similar pieces.
4. Use a subagent only when it saves reading in the main session.

## How to notice it

The usage of an agent is high although its task and its report are small.

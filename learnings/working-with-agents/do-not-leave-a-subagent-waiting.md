---
title: Do not leave a subagent waiting for more than five minutes
programs: Claude Code
evidence: measured
date: 2026-12-31
status: active
---

# Do not leave a subagent waiting for more than five minutes

## What happened

Subagents ran long commands and waited for them. After 7 pauses of more than five minutes, each next call
paid 269,000 new tokens instead of 9,000. In all, 9 such rewrites cost 2.2 million tokens.

## Why

The model service keeps the context of an agent in a cache for a short time. In our sessions it was five
minutes for subagents. After that, the whole context is stored again, and storing costs much more than
reading from the cache.

## How to avoid it

1. Tell each subagent: no command longer than four minutes.
2. Start anything longer from the main session, in the background, and end the turn.
3. Do not use `sleep` to wait for a result.

## How to notice it

In the usage log, one call of a subagent has a very large number of newly cached tokens after a gap in time.

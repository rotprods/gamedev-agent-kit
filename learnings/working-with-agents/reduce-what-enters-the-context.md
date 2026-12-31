---
title: Count new context, not only answers, when you look at the cost
programs: Claude Code
evidence: measured
date: 2026-12-31
status: active
---

# Count new context, not only answers, when you look at the cost

## What happened

We priced three long cloud sessions by kind of token. Storing new context was 42 to 48 % of the cost of the
main model, reading it again 31 to 38 %, and writing only 15 to 21 %. One finished chat was woken for an
answer of 52 seconds: it stored 171,662 tokens again.

## Why

A newly cached token cost about 40 times a token read from the cache. New context is every file that is
dumped, every picture, every long output, and the whole chat after a long stop or a compaction. Short answers
save little.

## How to avoid it

1. Ask tools for short output: no file contents in lists, always a limit.
2. Make a script that returns the summary of a job, so that the agent does not open five documents.
3. Do not wake a finished chat to ask something. Before you archive it, write what it knows into a short file.
4. Group what you ask of a stopped chat into one message.

## How to notice it

A very short answer in an old chat shows a large cost. Prices change: compute yours from your own log.

---
title: Give each agent a limit before it starts
programs: Claude Code
evidence: measured
date: 2026-12-25
status: active
---

# Give each agent a limit before it starts

## What happened

Several agents without a limit spent about 1,560 credits of a paid service. One of them reported 171, and
the balance went on falling after it had finished.

## Why

An agent sees its own cost, and often late. The balance is shared, so it shows what everybody spends.

## How to avoid it

1. Write a limit in the task, and a lower number at which it has to stop and ask. We use half.
2. Ask for the exact price of a paid step before it, and wait for a yes from the person who pays.
3. Do not start the next agent until the balance has stopped moving.

## How to notice it

The task says what to do and does not say when to stop.

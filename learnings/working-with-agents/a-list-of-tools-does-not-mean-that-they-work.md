---
title: Call one tool before you say that an MCP server works
programs: MCP clients, DaVinci Resolve, Unity
evidence: observed
date: 2026-12-30
status: active
---

# Call one tool before you say that an MCP server works

## What happened

One server listed 234 tools while its program was closed, and the first real call failed. Another showed 48
tools and an open port, and its calls ran out of time. In a third case the server listened on one port and
the editor was set to connect to another.

## Why

The list of tools comes from the server process. It does not need the editor. An open port shows only that
something listens.

## How to avoid it

1. Call one tool that reads and changes nothing, and look at its answer.
2. Compare the port of the running server with the port that is set in the editor.
3. Write "listed" and "answered" as two different states in your report.

## How to notice it

Your proof that it works is a tool count or a port check.

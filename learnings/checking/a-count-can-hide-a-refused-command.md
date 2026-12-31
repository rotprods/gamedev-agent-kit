---
title: A count at the end of a pipe can hide a refused command
programs: Shell, Git
evidence: observed
date: 2026-12-30
status: active
---

# A count at the end of a pipe can hide a refused command

## What happened

A command to delete 20 remote branches sent its output to `grep -c`. It showed 0 and no error. A single
deletion, run by itself, showed that the server refused with HTTP 403.

## Why

`grep -c` prints only how many lines match its pattern. The error message did not match the pattern, so it
vanished and the 0 told us nothing about what had happened.

## How to avoid it

1. Try one item alone and read the full output.
2. Check the result in the place that changed, here the list of remote branches.
3. Do not put a filter between a command that changes things and your eyes. Keep its exit code.

## How to notice it

A bulk action ends very fast with only a number, and you have never seen what its failure looks like.

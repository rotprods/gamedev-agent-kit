---
title: Count the files on the server before you say that they are saved
programs: Git
evidence: measured
date: 2026-12-30
status: active
---

# Count the files on the server before you say that they are saved

## What happened

An agent committed 14 textures to a branch. Only the text file beside them arrived. The check of the
repository passed. In the same project, work reported as fully saved lacked 52 full-detail models and all 47
scene files in the cloud drive.

## Why

`.gitignore` drops matching files with no message when you add a folder. The agent reported what it meant to
save, not what was there.

## How to avoid it

1. After a push, list the folder of the remote branch: `git ls-tree -r --name-only origin/<branch> <folder>`.
2. List what Git does not carry: `git ls-files -o -i --exclude-standard`.
3. Compare the count of files on disk with the count at the destination, temporary folders included.

## How to notice it

A folder on the server has its read-me and nothing else.

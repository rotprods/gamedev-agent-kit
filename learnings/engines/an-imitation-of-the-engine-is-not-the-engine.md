---
title: An imitation of the engine is not the engine
programs: Unreal Engine, C++20
evidence: observed
date: 2026-12-25
status: active
---

# An imitation of the engine is not the engine

## What happened

We had two C++ files that connect a small game to Unreal. Nobody had compiled them with Unreal. When we
looked closely, they had no module, no `Build.cs` and no `.uplugin`, and the shared header was not in any
include path. They could not have compiled.

Now a small imitation of the Unreal headers finds 7 of 7 faults that we add on purpose. The plugin still
has not been compiled with the real engine, and its README says so.

## Why

"Not compiled" sounds like "it surely compiles". An imitation checks your own logic and your function
signatures. It does not run the tools of the engine.

## How to avoid it

1. Write "never compiled with the real engine" where people will see it, until somebody does it.
2. Use the imitation to find faults early, and say which tools it does not replace.
3. Close it with the real thing: build, start, change level, quit, and a packaged game.

## How to notice it

A document says "ready for Unreal" and gives no version of the engine.

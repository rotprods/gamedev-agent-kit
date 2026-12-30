---
title: Keep the names of engine macros out of shared code
programs: C++20, Unreal Engine
evidence: observed
date: 2026-12-25
status: active
---

# Keep the names of engine macros out of shared code

## What happened

A function in plain C++ was called `check`. It passed every test outside the engine. When the file was
included next to a macro with that name, as Unreal has, it did not compile.

We saw this with a small imitation of the Unreal headers, not with the real engine.

## Why

A macro replaces the word everywhere, also inside a namespace.

## How to avoid it

1. In code that will be shared with Unreal, do not use `check`, `verify`, `ensure`, `TEXT` or `PI` as
   names.
2. Add a test that renames a function to `check` and expects the build to fail.

## How to notice it

Code that compiles on its own fails inside the engine, with an error in a line that looks right.

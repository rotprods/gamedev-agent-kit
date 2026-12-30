---
title: Fix the floating-point options, or the same game plays out differently
programs: C++20, GCC 12.2, Clang 22.1, Linux, macOS
evidence: measured
date: 2026-12-25
status: active
---

# Fix the floating-point options, or the same game plays out differently

## What happened

We ran the same recorded input for 7,200 steps and compared a hash of the final state.

| Compiler | Options | Hash |
|---|---|---|
| GCC | `-O0`, `-O1`, `-O2`, `-O3` | `f7d9…` |
| GCC | `-O2 -mavx2 -mfma` | `52e7…` |
| GCC | `-O2 -mavx2 -mfma -ffp-contract=off` | `f7d9…` |
| Clang | `-O2 -mavx2 -mfma` | `52e7…` |
| Clang | the same, with `#pragma clang fp contract(off)` | `f7d9…` |
| Clang | the same pragma and `-ffast-math` | `52e7…` |

The game looks the same, but the match is another one.

## Why

FMA instructions join a multiplication and an addition, and round once instead of twice. Fast math lets the
compiler change the order of the operations.

This breaks replays, network play that sends only the input, and tests that compare a hash.

## How to avoid it

1. Turn off contraction in the code that holds the rules: `-ffp-contract=off`, or the pragma in Clang.
2. Do not use fast math there.
3. Keep a recorded match and its hash as a test, and run it on each platform.

On an Apple M1 with Apple clang 17 and the pragma, `-O2` gives `f7d9…` too, and `-Ofast` gives `52e7…`.
We have not tested MSVC or consoles.

## How to notice it

A replay is right on one computer and wrong on another, or only in the optimised build.

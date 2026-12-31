---
title: A loop can change its length when you encode it
programs: ffmpeg, any engine
evidence: measured
date: 2026-12-31
status: active
---

# A loop can change its length when you encode it

## What happened

We made a loop of 48,000 samples, encoded it with `ffmpeg` 6.1.1 at its default settings and decoded it again. FLAC, Opus
and MP3 gave 48,000 samples. AAC gave 48,128 and Ogg Vorbis 47,872. It was one signal and one program. We did not
test an engine.

## Why

These formats work in blocks. The encoder adds samples to fill them, and not every decoder takes them away.

## How to avoid it

Decode the file that you ship and compare its length with the master. Do not call a format safe because of its name.

## How to notice it

`check_wav.py --loop --frames N`, of the skill `game-audio-check`, fails when the length is not the one that you give.

---
title: A new check must first pass files that are known to be good
programs: any checking program
evidence: measured
date: 2026-12-31
status: active
---

# A new check must first pass files that are known to be good

## What happened

We wrote a program that checks exported `.glb` models. Its tests passed: every planted fault was found. Then we gave it 82
published controller models that web pages already use. It refused 47, almost always for a default name or a handful of bad
triangles. After we changed those limits it refused 3, and said the rest in a note.

A second program finds roofs that a public height grid kept as ground. In a town over a gorge it marked 27 of 163 buildings: on
broken ground, slope looks like a roof. After it compared each building with how uneven the ground around it is, it marked 18.
It still found 24 of 31, 26 of 28 and 28 of 33 roofs of 3, 5 and 8 m that we had planted.

Later an agent that had not written them tried to break three more of our checks. All their tests passed, about 90. In 39 inputs of
its own it found 20 faults, and 8 of them told the user something false. Noise with an even spread passed as real grain, because our
tests only had Gaussian noise. A tile that floated passed, because it was an instance.

## Why

Planted faults show that a check can say no. They do not show that it can say yes. We had taken habits of clean files for
rules: they are advice, not faults.

## How to avoid it

Before you ship a check, run it on many real files that you did not make. For each refusal decide: a real fault, or a
limit that is only a note. Then let somebody who has not read your tests make new broken files: yours have the faults you thought of. Write next to each limit where it comes from. A limit nobody measured is a note, not a fault.

## How to notice it

Count refusals on good files and misses on broken files, and give both numbers together. One of them alone says little.

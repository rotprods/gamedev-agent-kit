---
title: Turn on only the editor tools that the task needs
programs: Unreal Engine 5.8
evidence: cited
date: 2026-12-25
status: active
---

# Turn on only the editor tools that the task needs

## What happened

In a [talk by Epic about agents in Unreal](https://www.youtube.com/watch?v=k0tgmrBuIJc), the speakers say
that the description of the material tools takes from 2,000 to 26,000 tokens, and that of the Niagara
tools almost 250,000. Some programs cut the list without a clear warning, and the agent then works without
knowing what it can do.

We have not measured these numbers.

## Why

The agent reads the description of every tool that is on, before it does anything.

## How to avoid it

1. Turn on the set of tools for this task, and turn it off after it.
2. Do not connect a server "in case it is needed".
3. If a simple thing, such as making a material, takes more than a minute, look at the tools before you
   blame the model.

## How to notice it

The agent tries names at random, or says that it has no tool for something that you can see in the editor.

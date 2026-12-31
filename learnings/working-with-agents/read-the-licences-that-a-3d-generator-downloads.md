---
title: Read the licence and memory need of each model that a 3D generator downloads
programs: TRELLIS.2 (community port for Apple Silicon), local image-to-3D tools
evidence: cited
date: 2026-12-30
status: active
---

# Read the licence and memory need of each model that a 3D generator downloads

## What happened

A port of an image-to-3D model for Apple Silicon has MIT code. It also downloads two other models with their
own terms: a background remover that is CC BY-NC 4.0 (no commercial use without a licence) and a gated image
model with a custom licence. Its authors report about 18 GB of memory at the peak, recommend 24 GB or more,
and need about 15 GB of disk. Source: <https://github.com/shivampkumar/trellis-mac>. Nobody here ran it.

## Why

The licence of a repository does not cover the weights that it downloads. "Does not need CUDA" does not say
how much memory it needs.

## How to avoid it

1. List every model that the install downloads, and read each licence.
2. Compare the peak memory with the machine that will run it, with your other programs open.

## How to notice it

The install asks you to accept terms on a model page, or the download is many gigabytes.

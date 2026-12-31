---
title: Test a viewer by changing its state, not only with still pictures
programs: Three.js, Playwright
evidence: measured
date: 2026-12-31
status: active
---

# Test a viewer by changing its state, not only with still pictures

## What happened

A browser viewer of a landscape passed its still pictures. A test that changed its state found seven checks that failed: the
binoculars kept the camera under water, a change of hour left birds in the air, a sound that did not load stopped the next try, and
others. After the corrections, none failed.

## Why

A still picture opens the viewer in one state. These faults live in the step from one state to another.

## How to avoid it

1. List the states: hour, zoom, under water, sound, tab hidden and back.
2. Go in and out of each one, and from each one into the others. Check the state after each step.
3. Make a download fail on purpose, then let it work and try again.
4. Let time pass in the test by calling the step function, not by waiting. Turn the drawing off, and it runs fast.
5. Run the test on the old version. It has to fail there.

## How to notice it

Every picture is good, and people say "it got stuck".

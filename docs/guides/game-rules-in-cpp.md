# Keep the rules of the game out of the engine

Rules in plain C++ can be tested in milliseconds, without an editor, and merged as text. The engine draws,
plays sounds and passes the input. A small working example is in
[`lab/room-kit`](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/room-kit/README.md).

## What goes where

| Question | It goes in |
|---|---|
| Does it decide who wins, what opens or how much damage is done? | the core: plain C++ |
| Does it only translate or connect? | the adapter: a thin layer of engine code |
| Does it only change how it looks or sounds? | the engine |
| Is it a measure or a setting? | a data file |

## Rules of the core

1. No engine, files, clock, global random numbers, threads or dynamic memory.
2. The state can be copied. To undo is to keep the copy from before.
3. The step is fixed. Time is added up in whole numbers.
4. The input belongs to the step, not to the frame.
5. One function, `valid(state)`, says what must always be true.
6. The save has a version, and loading checks all of it.

## A new rule

1. Write the behaviour in one sentence, and what must always be true.
2. Write the test, and see it fail.
3. Write the rule.
4. Add a fault on purpose that this test must find.
5. Run every check.

If the rule needs to ask the engine for something, stop. Add that value to the input of the step instead.

## A fault

1. Repeat it with recorded input, and turn it into a test that fails.
2. Correct the cause.
3. Look for the same pattern in the rest of the code. Agents copy what they find.

## The compiler can change the game

With the same input, two builds can end in a different state. It breaks replays, network play and tests that
compare a hash. The numbers and the way to avoid it are in [this
lesson](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/game-code/fix-floating-point-options.md).
For network play, round inputs to the form that is sent before you simulate: [several players](multiplayer.md).

## Levels of checking

| Level | What it checks | How |
|---|---|---|
| 1 | data that must agree | asserts that the compiler checks |
| 2 | the rules | the tests of the core, on each change |
| 3 | life cycle and network | the test system of the engine, without a window |
| 4 | the packaged game | a bot that plays for more than 100 seconds |
| 5 | the look | a fixed camera, judged by somebody who did not make it |
| 6 | if it is fun and clear | a person who plays |

No level replaces the next one. A good check has a time limit, gives a number or a place, goes through the
case that it says it tests, and uses the same input as the player.

## From a complaint to a number

| Somebody says | You can measure |
|---|---|
| "it is hard to hit" | hits out of several hundred shots at a moving target |
| "the messages cover the view" | an area in the middle that no message may enter |
| "the light looks false" | the difference between sun and shade, against a photo |
| "it stutters" | the 99th percentile of the frame time, not the mean |

---
name: playtest-probe
description: Use when an agent has to test a game or prototype, before saying that a game works or responds, or when somebody asks if it is boring or fun.
---

# Playtest probe

Run the levels in order. Stop at the first failure. Record build, seed, resolution and machine. A check that you could
not run is **unknown**, not a pass and not a failure.

## Level 0: it can be entered

Pass the menus as a player does. Confirm from game state that play started. Changing pixels may be a loading screen or a
menu. If you cannot get in (pointer lock, fullscreen), the game is not assessed; do not report it as unresponsive.

## Level 1: it responds

- Record with no input first. A change counts only above that noise (start with 3 times its 95th percentile).
- For each action: wait 0.9 s, press for 90 ms (hold movement keys 0.6 s), watch 1.2 s.
- The change must also beat the largest change in the same length of time just before the press. Idle animation and
  weather pass the first test and fail this one.
- Sound counts if it is over 2 times the recent level and audible.
- If you guessed the controls, silence means unknown.

## Level 2: it survives

5 minutes of seeded random input: 70 % key presses (220 to 620 ms), 20 % mouse moves, 10 % clicks, 0.7 s pause after
each. Do not click sign-in, settings, credits or close. Cut into 20 s windows: in at least 80 % the change must pass the noise of a still view.
Fail on a hung main thread or memory that keeps growing. A shorter run is unknown. A JavaScript heap does not show GPU
leaks.

## Level 3: choices matter (our proposal)

Same seed, several runs each: idle, random, one action only, a competent player. Warning signs: idle gets far; one
action does as well as playing; competent runs are all alike. Some calm, story or turn based games break these on
purpose: write the intended feeling first.

## Level 4: a new person plays

Stay silent. Write what they do. Polite praise is not evidence.

## Verdict

- NOT ASSESSED: nobody got in.
- BROKEN: level 1 or 2 fails.
- BORING-RISK: a bot or a person shows a warning sign. Change one rule, repeat with the same seed.
- NO-SIGNAL: no warning sign and no person yet.
- KEEP: a new person finished without help and chose to go on.

The subagent `playtest-prober` runs levels 0 to 2 only. Its RESPONDS is not KEEP, and its NOT EVALUATED is NOT ASSESSED here.

Never write "fun" from bot runs. List the levels run and not run.

## Status

Tried once in writing: how to test a small browser game. The two test plans made with this skill had all nine points of a list
written before; the two made without it had about half. They lacked the measure with no input first, and the rule that
"I could not test it" is not a pass. The numbers come from other people's code. Nobody has tested a game with
it yet. In an older test, three agents without any skill found the three defects that we had hidden in a small game: what this one adds is
an honest report, not a sharper eye.

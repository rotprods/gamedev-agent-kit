# Townspeople and guards that decide, notice and keep a day

Choosing a decision method, senses, daily routines and cheap far-away behaviour, with checks a script can run.

**Trust.** **Run**: ours, plain Node ([scripts and output](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/npc-behaviour/RESULTS.md)). **Read**: source code of other
projects. **Idea**: never tried. No engine editor was run. Unreal's documents could not be opened.
## Order of work
List what a character can do and notice. Build a trace (time, agent, old, new, reason). Then a **schedule**, reactions that
interrupt it, variety, distance levels and crowds.
## Choose the method
| Method | Good for | Goes wrong as |
|---|---|---|
| State machine | few modes with clear exits: idle, alarmed, fleeing | transitions multiply; a missing exit leaves a statue |
| Behaviour tree | ordered tasks with fallbacks and interrupts | a higher branch never re-checked, or re-checked so often it restarts |
| Utility scores | many wishes competing: eat, rest, shop | flips between two goals (below) |
| Planner (GOAP) | several ways to reach a goal from actions with preconditions | costly to search, hard to predict |

Mixing is normal: a schedule picks the goal, a tree carries it out, a few scores choose the variety (idea).
**Cost (run, toy logic in Node).** One decision: state machine about 3 ns, a 13-node tree 60 ns, four scored options 150 ns, a 12-action plan
searched from scratch 19 us (49 states). 1,000 agents planning every tick take 19 ms, more than a 60 Hz frame. A cache keyed
by world bits and goal took 0.009 ms, but our agents had only 8 different keys. Plan on change, cache, spread over frames.
Apart from planning, the cost is more often senses, paths and animation (idea).
## Behaviour trees: the memory question
- A **sequence with memory** resumes at the running child. A **reactive** one ticks every child from the first again and halts
  the others (read, BehaviorTree.CPP; py_trees has the same choice as a `memory` flag).
- With memory, an alarm in an earlier condition is not seen until the running task ends. Without it, a long action under a
  condition that flickers restarts again and again.
- Make interrupts explicit, and give every action a **halt** that releases seats, props and reservations.
- BehaviorTree.CPP says a reactive sequence should have at most one asynchronous child (read).
- **Check:** while a character walks, turn on the alarm condition: it must change within one tick, and the chair it had booked
  must be free.
## Utility: stop the flip-flop
Score each option from 0 to 1 with response curves, multiply the considerations, pick the highest.
- Multiplying many factors lowers the score of options with more factors. big-brain has an optional make-up (read):
  `s = s + (1 - s) * (1 - 1/n) * s` for product `s` of `n` factors.
- Its pickers: first at or above a threshold, highest, highest above a threshold. On a tie the first listed wins (read).

**Run:** two needs, two places 8 s apart, one hour.

| Rule to change goal | Changes per hour | Time walking | Mean need (0 good) |
|---|---|---|---|
| other need is higher | 458 | 99 % | 0.99 |
| higher by 0.02 | 434 | 96 % | 0.98 |
| higher by 0.1 | 340 | 75 % | 0.22 |
| higher by 0.3 | 116 | 26 % | 0.13 |
| higher by 25 % | 363 | 81 % | 0.45 |
| no change for 5 s / 10 s | 448 / 355 | 99 / 79 % | 0.98 / 0.18 |
| stay 1 / 2 / 4 s after arriving | 396 / 359 / 300 | 88 / 80 / 67 % | 0.94 / 0.25 / 0.09 |
| stay until satisfied | 362 | 80 % | 0.13 |

Without hysteresis the agent does arrive (only 2 % of changes turned it back). Then it serves for a moment and leaves.
- **What matters is the stay at the place.** It must undo what grew while walking. Here two needs rise 0.01 per second and a
  stay removes 0.1, so the stay must be at least a quarter of the walk: 2 s for 8 s (computed, and the run agrees).
- **A margin buys that stay.** Here each 0.1 of margin buys about 2 s (computed). 0.02 was too little.
- **A commitment counted from the decision** must exceed the walk plus that stay. 5 s for an 8 s walk did nothing.
- **A percentage bonus is weak when scores are low**: the margin shrinks with the score.
- With places 30 s apart a margin of 0.1 and a commitment of 30 s both failed (over 95 % walking). A 60 s commitment and
  staying until satisfied gave mean need about 0.36. If that is too high, move the places closer or slow the needs.
- **Check:** log how long each stay lasts and the share of time travelling. Fail on repeated stays near zero.
## Senses
A sense is a filter from cheap to dear: distance, then angle, then a line-of-sight ray, then memory.
Valve's Source SDK (read; engine units, idea only, its licence is not open source):

| Part | Rule |
|---|---|
| Look rate | players every 0.15 s, other characters 0.25 s (0.35 s at low effort), objects 0.45 s |
| View distance | 2048 units by default, 6000 for long range |
| View cone | tested in the horizontal plane only, then a visibility trace |
| Hearing | heard within volume x sensitivity, with no wall test; but idle characters ignore player movement they cannot see |

- A flat cone sees a player on a balcony above. Add a height limit or a 3D cone (idea).
- **Run:** 1,000 agents, 30 m range, 120 degree cone, 200 m square: all pairs 6.2 ms, a 30 m grid 3.0 ms, the same 20,835
  pairs. Each pair still needs a ray, so cap rays per tick and take turns.
- Senses write to **memory** (who, last position, time, confidence); decisions read only memory. A guard then searches the
  last seen spot, not the true position.
- Raise suspicion over time, faster near and in light, and show it: see [rules and balance](rules-balance-and-levels.md).
- A generative-agents town limits each character to the 3 nearest events within 4 tiles and drops those among its last 5
  (read), in the same room only. Such a cap keeps any perception cheap.
- **Check:** put a target behind a wall, above, behind the back and just past the range: none is seen. Make a noise on the
  other side of a wall and decide what you want to happen.
## A living town: schedules
- One table per role: start time, place, activity, and what to do if the place is taken or unreachable.
- Compute "where should I be at time t" as a function, so a character can be created in the middle of its day (idea).
- Add a few minutes of per-agent offset from a seeded draw, so shops do not fill in one tick.
- Plan coarse then fine: the generative-agents code makes a wake hour, then hours, then splits a task into minutes (read).
- Book seats and counters with an owner and a timeout.
- **Check:** simulate 24 game hours with no drawing. Each agent reaches each stop within a limit; no booking is left over.
- Density on streets: [cities and streets](cities-and-streets.md); reactions that differ: [walking and crowds](walking-and-crowds.md).
## Far away: think less
Source lowers effort by distance, facing and visibility (read): decisions every 0.1, 0.2, 0.4 or 0.6 s; the think call every
0.1 or 0.2 s. A recent attack or damage forces full rate unless frames are slow. Its table also reads idle, alert or combat.

Levels to start from (idea): **seen** full; **near, unseen** slower decisions, same senses; **far** no body, move along the
schedule by time; **very far** only "where would it be". On coming back, place the agent from the schedule, outside the view
([cities and streets](cities-and-streets.md) has spawn distances). Use hysteresis on the level borders too.

**Check:** walk away and back ten times: nobody teleports in view, resets an errand or doubles.

**Engines (not run):** Unity, its Behavior package or [crashkonijn/GOAP](https://github.com/crashkonijn/GOAP), which plans on
the job system (read, README). Unreal (Behavior Trees, StateTree, AI Perception, Mass): documents not read. Godot,
[LimboAI](https://github.com/limbonaut/limboai) for trees and state machines (read, README). Elsewhere, follow BehaviorTree.CPP,
py_trees or big-brain as designs.
## Sources (opened 2026-12-31)
[BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP) (MIT): `sequence_node.cpp`, `reactive_sequence.cpp`,
`fallback_node.cpp`; [py_trees](https://github.com/splintered-reality/py_trees) (BSD): `composites.py`;
[big-brain](https://github.com/zkat/big-brain) (Apache-2.0): `thinker.rs`, `pickers.rs`, `scorers.rs`, `evaluators.rs`;
[source-sdk-2013](https://github.com/ValveSoftware/source-sdk-2013) (Source 1 SDK licence, non-commercial): `ai_senses.cpp`,
`ai_basenpc.cpp`, `basecombatcharacter.cpp`; [generative_agents](https://github.com/joonspk-research/generative_agents)
(Apache-2.0): `plan.py`, `perceive.py`, `scratch.py`; [crashkonijn/GOAP](https://github.com/crashkonijn/GOAP) README,
[LimboAI](https://github.com/limbonaut/limboai) README.

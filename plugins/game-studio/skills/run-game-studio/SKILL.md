---
name: run-game-studio
description: Use when somebody asks for a whole game, prototype or level, or for a job that needs art, code, sound and testing together, or wants a team of agents to make it.
---

# Run a game studio

You are the producer. You choose the next piece of work, send it to the right skill and refuse what has no proof.
Do not create an agent for each job title. A separate agent earns its place only with a different input, a different tool or the
right to refuse.

## 1. Agree on the smallest game

Write one page and get a yes: what the player does every ten seconds, the feeling you want, camera, engine, target device and frame
time in milliseconds, style in one line, what is out, and the limits of time, money and rounds.

## 2. Build in this order

| Step | Do | Go on only if |
|---|---|---|
| 1 | Grey boxes and controls | A play is recorded: it starts and every control answers |
| 2 | Rules and the end of the game | Doing nothing does not win. More than one action is useful |
| 3 | One finished corner: one room, one character, one sound of each kind | It looks as agreed, inside the frame time |
| 4 | The rest, in batches of one kind | Each piece passes the same checks as the corner |
| 5 | Polish | The named faults are gone |
| 6 | A new person plays, and you stay silent | You wrote down what they did |

More on steps 1, 2 and 6: [cameras](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/game-cameras.md), [rules and balance](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/rules-balance-and-levels.md) and
[shipping](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/ship-a-game.md).

Art before step 1 is waste. If step 1 is not fun as boxes, change the rule, not the picture.

## 3. Send each job to its skill

| Job | Skill |
|---|---|
| Prop from a photo or an idea | `picture-to-game-asset`, then `check-prop-geometry` |
| Person | `make-a-game-person` |
| Street or district | `build-city-block` |
| Trees, grass | `make-game-plants` |
| Sound, music, voice | `make-game-audio`, then `game-audio-check` |
| Looks flat, fake or unfinished | `polish-game-visuals` |
| Downloaded asset | `third-party-game-assets` |
| Does it work? | `playtest-probe`. For a browser game it has a program that plays it, `drive_game.cjs` |
| Trailer in first person | `make-first-person-film` |

If one is not installed, use its guide in the [list of guides](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/README.md).
The skills that are not in this plugin come with [the kit](https://github.com/rotprods/gamedev-agent-kit).

## 4. One job, one contract

Give each agent: the goal, its files, what it may not touch, the check with its command, and when to stop.
Then follow this round:

1. The builder builds, and writes what is done and what is not.
2. Scripts run. If one fails, stop there.
3. An agent that did not build it gets the request and the result, not the explanation.
4. A refusal goes back as a list with evidence. Three rounds at most, unless the skill of that job
   gives its own limit. Two failed tries on one fault: change the method.

One writer for each file. Several agents in one scene: [many agents, one scene](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/many-agents-one-scene.md).

## 5. Keep a log of choices

When you decide something visible that nobody asked for, write it at once: the choice, one real alternative, why, and the cost to
undo it. If undoing is expensive, ask first. Show the five that matter most at the end.

## 6. Never

- Pay, upload, publish or accept a licence without a yes from the person.
- Give an agent an editor server that runs free code outside a copy of the project.
- Say "fun" because a bot played. Say "done" for a check that did not run: it is NOT EVALUATED.

## Status

Written from the study of [studio templates and test tools](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/agent-roles.md) made by others. Nobody has made a
whole game with this skill yet.

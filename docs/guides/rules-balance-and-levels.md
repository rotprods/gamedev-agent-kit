# Rules, balance and levels that can be cleared

For difficulty, prices, chance, levels that can be finished and the tuning of numbers. It does not tell if the game is fun.

**How far to trust it.** The method is **read**: seen in the source of
[Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) or
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills). We ran neither.
**Computed** marks arithmetic of ours, **idea** something nobody tried. The first ships no bot, and in what was read we
saw no economy simulator and no tuning by simulation.

## Decide first

| Question | Why |
|---|---|
| What does the player do most, and how is it won and lost? | The bots and the sheet (steps 1 and 3) follow from it |
| Which numbers have a target? | A number without one cannot be judged (step 5) |
| Who may change a range or target? | The person, not the agent that must pass it |
| Fixed step and seeded chance? | Without both, no recorded clear can be replayed |

**Short of time:** one config file, both bots and one recorded clear per level. Say that balance is not assessed.

## 1. Write a one-page sheet

One line each: main action, first minute, win, loss, first reward, numbers with targets, proof. For each default write
**what, why, and when to break it**. The first source's 69 genre sheets use that form. They give no timings or ranges and call
themselves unmeasured.

| Kind | Start from | Prove or check |
|---|---|---|
| Action | Hit area a little inside the sprite, pickup area a little outside | Draw the shapes over a capture |
| Bullet game | Small hit core, shots over effects, always a way through | No spot safe from all patterns |
| Side brawler with depth | Attacks nudge you into line with the enemy | Offset half the depth tolerance: still a hit |
| Stealth | Sight cones drawn, faster suspicion near and in light, guards search the last seen spot | Play each rule once |
| Turn-based tactics | The shown hit chance is the real one | Step 6 |
| Idle | A reset for a lasting bonus ("prestige") shows the gain first | Simulate to the end of the shop (step 7) |
| Physics puzzle | Judge a shot only when all bodies rest | A recorded clear (step 2) |
| Logic puzzle | Safe first click, no guess | A solver over many seeds (step 2) |
| Runner | Each generated piece is passable at the speed it appears | Test every piece at its lowest and highest speed (idea) |
| Rival or partner bot | Human delay, misses, no sight through walls. A partner never blocks a door | Log delays and sight |

For a mix of two kinds, give each system (controls, death and saving, economy, enemies) one parent. Build first the one
moment where one side's action changes the other's system.

**Check:** point at each line of the sheet in the running game, or mark it missed with a reason.

## 2. Prove that each level can be cleared

| Kind of level | Proof |
|---|---|
| Made by hand | It is saved as finished only after its maker plays it to the goal |
| Physics, which no solver can search | Fixed step, and one recorded clear kept per level |
| Logic puzzle | A solver clears it by reasoning from the first move |
| Generated | A passability test on every piece or board. A failed seed fails the build |

1. Record the input per simulation step, not per frame.
2. Replay every recorded clear on each change. With each, store a hash of the level and rules files (idea): when it
   differs, record again or show that the old clear still works.
3. In a physics game, wait for rest before the verdict: a wobbling tower can still fall.

Compute jumps before gaps ([rooms and interface](rooms-and-interface.md)). Play in grey first ([scenes](scenes-and-levels.md)).

**Check:** run one recorded shot at two frame rates and compare the final state. Block a goal in a copy: the replay must
fail.

## 3. Two bots: one must win, one must lose

Writing both for each game is our advice (idea): the first source's driver can run them, but its
current build skill tells the agent to write no robot player. The driver (fixed step, seed, replay, stuck detector) is in
[play a game with an agent](play-a-game-with-an-agent.md).

- Each step, the bot gets the scene name and a frozen **copy** of the state. It returns the keys to hold. It can play, but
  it cannot change the game.
- The winning bot must reach the win screen, the losing bot the loss screen.
- A run ends 300 steps (5 s at 60 per second) after the end screen, half a second after leaving it, or at a 600 s cap.
- A bot that throws gets its own result row. A missing bot is **not assessed**, never a pass.

Let the game log three kinds of event: **act**, **result**, **reward**. The source counts these and fails only a screen that
does not respond or end, or a setback never left; the Loop and Restart fail rules below are ours (idea). Read from the run:

| Row | Fails when |
|---|---|
| Loop | act, result or reward is 0, or there is no second act after the first reward |
| Restart | a loss is not followed by a playable run |
| No exit | an end screen was reached and never left |
| No recovery | a scripted setback (the game sets a flag while it shows it) is still set at the end |

For pressure, the game keeps `margin` from 1 (safe) to 0 (lost): health, food or distance left. Report the
lowest value, the mean and the share of play at 0.25 or less, for an idle bot and an active one. It shows a game that is
never tense or always losing, not whether the difficulty is right.

**Check:** plant a results screen that ignores input, then remove the reward: each must show its row.

## 4. Formulas: state the range and test its ends

For each formula write the expression, every variable with unit and range, the clamp, the lowest and highest result with
the inputs that give them, and one worked example. Example (computed):

```text
hit    = max(min_hit, damage - armour)     health points per hit; min_hit > 0
hits   = ceil(health / hit)                hits to kill
ttk    = (hits - 1) / rate                 seconds from first hit to kill; rate = hits per second
health 100, damage 12, armour 0, rate 2:   hits 9, ttk 4.0 s
same with armour 20, min_hit 1:            hits 100, ttk 49.5 s
```

Evaluate the formula at every corner of the ranges, and reject division by zero, negative damage and results no one could
play. Corners find the extremes only if the result only rises or only falls with each variable. Else sample a grid.

## 5. Judge balance only against targets

- Each value is compared with a written target: a fixed list of values, or a design range. If the list and an old document
  disagree, the list wins.
- A value without a target is listed as "no stated range, not judged", and the verdict is **not assessed**, not healthy.
- Never infer a range from the data itself. An agent would invent a plausible one and pass its own numbers.

**Check:** add a stat with no target to a test copy: the verdict must not be healthy.

"Too easy" or "all the same": first add or change a **rule** that raises pressure or gives a new choice (a growing threat,
a chase, a new hazard or tool). Then move numbers. More health and damage makes the same play longer.

## 6. Chance with a pity timer

A pity timer gives the item on the N-th draw after the last one, if chance has not. It raises the real rate above the
written one.

```text
real rate = p / (1 - (1 - p)^N)        mean draws per item = (1 - (1 - p)^N) / p
p: base chance per draw, 0 to 1. N: draw that is certain. One counter, reset by every hit.
```

| Written | N | Real rate (computed) | Base for a real rate equal to the written one |
|---|---|---|---|
| 12 % | 10 | 16.6 % | about 4.1 % |
| 3 % | 30 | 5.0 % | none: the pity alone gives 1/30 = 3.3 % |

In the 3 % row, 41 % of cycles (0.97^29) last to the 30th draw. Our simulation, 2,000,000 draws per row, gave 16.6 % and 5.0 %.

```python
def real_rate(p, n):
    """Long-run share of draws that hit. p: base chance. n: this draw after the last hit is certain."""
    if p < 1e-12:
        return 1 / n
    return p / (1 - (1 - p) ** n)

def base_for(target, n):
    """Base chance that gives this real rate, or None if the pity alone already gives more."""
    if target < 1 / n:
        return None
    low, high = 0.0, target
    for _ in range(60):
        mid = (low + high) / 2
        if real_rate(mid, n) < target:
            low = mid
        else:
            high = mid
    return high

def draw(rng, p, n, misses):
    """One draw. Returns (hit, new miss count). Save the count with the player."""
    hit = misses + 1 >= n or rng.random() < p
    return hit, 0 if hit else misses + 1
```

- **Several tiers change the numbers.** With one roll for 3 % legendary and 12 % rare (pity 30 and 10), our simulation gave
  5.0 % legendary and 14.8 % rare when a legendary also reset the rare counter, 16.4 % when it did not. Simulate your own
  rules, 100,000 draws or more.
- **Shown odds.** If misses are softened (the chance rises after a miss), show the chance of the next roll, or say that the
  number is the base chance.
- **Check:** count the rate in the game's own draw code, split by the previous result.

## 7. Economy

For each currency list what creates it (faucets), what destroys it (sinks), how much each sink can ever take, and the
surplus over time. A shop that can be bought out is a sink that ends: inflation starts. A loop with no sink is a
critical fault.

```text
balance[t+1]  = balance[t] + earned[t] - spent[t]                  t: one session
sink ratio    = sum(spent) / sum(earned)
Gini          = sum over all pairs |x_i - x_j| / (2 n^2 mean)      x: balances of n players; 0 = all equal
cost(k)       = base × growth^k                                    k: purchases so far (idea: a common shape)
wait(k)       = cost(k) / income                                   income per second; idea: plot it over k
```

| Figure | Placeholder target in the source (no data behind it) |
|---|---|
| Sink ratio | 0.7 to 0.9 |
| Wealth Gini | under 0.4, warn above 0.5 |
| Players at the currency cap | under 5 %, warn above 10 % |

Simulate a few kinds of player (casual, steady, greedy; idea) with the game's own rule code until the shop is empty.
**Check:** name the session where each ending sink runs out.

## 8. A tuning panel whose values get back into the code

All tuning lives in one config file. A number has `value, min, max, step`; a choice has a value and options. The panel
builds a slider or buttons for each.

1. Save a browser change as `{value, was}`. Apply it only while the file still holds `was` and the value still fits, else
   drop it. So an old saved value cannot override a newer file.
2. Show the panel only on a local file or localhost. Leave it out of shared builds, and hide its hint during tests.
3. "Save" also copies lines `key old → new`. A script applies them, one result per line: set, same, moved (the file no longer
   holds `old`), out of range, unknown, unreadable, bad line, other game.
4. The script writes only the number, keeps comments and line ends, refuses a block from another game, and logs date, key,
   old, new and the person's words. It widens `min` or `max` only when the person asks.
5. Give the keyboard back: blur a slider on pointer release and a button after its click, keep key presses inside the panel,
   listen for the panel's toggle key in the capture phase, and round values to the decimals of `step`.

Pin the values that the person liked ([play a game with an agent](play-a-game-with-an-agent.md), step 5).

**Check:** feed one stale, one out-of-range and one good line: only the good one changes. Save a slider value, edit the same
key in the file, reload: the file wins. Drag a slider, press an arrow: the game reacts.

## 9. What only a person can judge

Fun, whether hard feels fair, whether a reward is wanted and whether one more round is tempting. Bots, rates and margins
show that rules can be reached and what they give. They do not show that anybody wants them.

- Give a person the build and the panel. Ask for their words, not for numbers (idea).
- Turn each complaint into a rule or a measure ([rules of the game](game-rules-in-cpp.md)).
- Report "fun: not judged" until a person has played.

[Sources, one by one](../sources/README.md)

#!/usr/bin/env python3
"""How many sessions to see a completion rate fall from 60 % to 55 %? Simulated. Standard library only."""

import math
import random

rng = random.Random(7)
P, Q, TRIALS = 0.60, 0.55, 3000


def binomial(n, p):
    # sum of n coin flips, taken 53 random bits at a time through random(); exact, only slow for huge n
    r = rng.random
    return sum(r() < p for _ in range(n))


def significant(a, n, b, m):
    pool = (a + b) / (n + m)
    se = math.sqrt(pool * (1 - pool) * (1 / n + 1 / m))
    return se > 0 and abs(a / n - b / m) / se > 1.96


def rate(n, p, q, trials=TRIALS):
    return sum(significant(binomial(n, p), n, binomial(n, q), n) for _ in range(trials)) / trials


z = 1.959964, 0.841621
pm = (P + Q) / 2
n80 = math.ceil(
    (z[0] * math.sqrt(2 * pm * (1 - pm)) + z[1] * math.sqrt(P * (1 - P) + Q * (1 - Q))) ** 2
    / (P - Q) ** 2
)
print(f"formula, 80 % power, two groups, alpha 0.05: {n80} sessions per group")
print("\n## 1. one session per player: how often is the drop seen, and a false alarm raised?")
for n in (100, 400, 800, n80, 3000):
    print(
        f"n={n:5} per group  seen={rate(n, P, Q):.3f}  false_alarm={rate(n, P, P):.3f}  "
        f"95% half-width of one rate=+-{1.96 * math.sqrt(P * (1 - P) / n) * 100:.1f} points"
    )

print(
    "\n## 2. look at the running result every day, stop at the first 'significant' (no real difference)"
)
for looks in (1, 5, 10, 30):
    step, hits = 1500 // looks, 0
    for _ in range(TRIALS):
        a = b = 0
        for k in range(1, looks + 1):
            a += binomial(step, P)
            b += binomial(step, P)
            if significant(a, k * step, b, k * step):
                hits += 1
                break
    print(f"looks={looks:2}  false_alarm={hits / TRIALS:.3f}")

print("\n## 3. several sessions per player, players differ in skill, no real difference")


def group(players, per):
    total = 0
    for _ in range(players):
        skill = rng.betavariate(
            P * 2, (1 - P) * 2
        )  # each player has an own completion rate, mean P
        total += binomial(per, skill)
    return total


for per in (1, 3, 10, 30):
    players = 1500 // per
    naive = fair = 0
    for _ in range(TRIALS // 2):
        ga, gb = [], []
        for g in (ga, gb):
            for _ in range(players):
                g.append(binomial(per, rng.betavariate(P * 2, (1 - P) * 2)))
        n = players * per
        naive += significant(sum(ga), n, sum(gb), n)

        # fair test: one number per player (that player's share), compare the means
        def ms(g):
            x = [v / per for v in g]
            m = sum(x) / len(x)
            return m, sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)

        (ma, va), (mb, vb) = ms(ga), ms(gb)
        fair += abs(ma - mb) / math.sqrt(va + vb) > 1.96
    print(
        f"sessions per player={per:2} players={players:4} sessions={players * per}  "
        f"false_alarm by session={naive / (TRIALS // 2):.3f}  by player={fair / (TRIALS // 2):.3f}"
    )

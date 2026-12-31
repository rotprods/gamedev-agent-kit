# Behaviour experiments: what was run (2026-12-31)

Versions: Node v22.24.0, no packages. Linux cloud machine, 4 cores, one used, no GPU. One run; compare rows, not machines.
Run in the folder: `node cost.mjs` and `node dither.mjs` (`lib.mjs` supplies the seeded random numbers).

## cost.mjs: one decision for 1,000 agents (under 30 s)

The four approaches choose among similar behaviours; they are small on purpose. The 1,000 agents give only 8 different (world bits, goal) keys, so the cache row is a best case. The GOAP search uses a plain array as open
list and is not tuned, so read its row as "search costs about this", not as a limit.

```
node v22.24.0
state machine (switch)                       median    0.003 ms per 1,000      0.00 us each
behaviour tree (13 nodes, from the root)     median    0.058 ms per 1,000      0.06 us each
utility (4 options, 1-3 curves)              median    0.149 ms per 1,000      0.15 us each
GOAP, plan every tick (12 actions)           median   19.016 ms per 1,000     19.02 us each
  states expanded per plan: 49
GOAP, cached by (world bits, goal)           median    0.009 ms per 1,000      0.01 us each
sight, all pairs, range + cone               median    6.196 ms per 1,000      6.20 us each
sight, 30 m grid, range + cone               median    2.969 ms per 1,000      2.97 us each
visible pairs: 20835 (each would still need an occlusion ray) 
```

## dither.mjs: hysteresis in a utility agent (about 10 s)

Two needs from 0 to 1 rise by 0.008 to 0.012 per second. Each is lowered by 0.1 per second only at its own place. The agent
scores each goal by its need. `add v`: the other must beat the current by v. `mul v`: by the factor v. `commit s`: no change
for s seconds, counted from the decision. `stay s`: no change until s seconds were spent at the place. `latch`: stay until the
need is below 0.05. "turned back" is the share of changes made before arriving.

```

places 8 s apart, mean of 50 agents over 1 simulated hour, step 0.1 s
rule           changes/h   walking   mean need   worst need   turned back
none                458       99%       0.99        1.00        2%
add 0.02            434       96%       0.98        1.00        0%
add 0.1             340       75%       0.22        0.49        0%
add 0.3             116       26%       0.13        0.44        0%
mul 1.1             380       84%       0.91        0.99        0%
mul 1.25            363       81%       0.45        0.56        0%
mul 2               363       80%       0.17        0.40        0%
commit 5            448       99%       0.98        1.00        1%
commit 10           355       79%       0.18        0.51        0%
commit 30           120       26%       0.13        0.62        0%
latch               362       80%       0.13        0.40        0%
commit 60            60       13%       0.21        0.88        0%
stay 1              396       88%       0.94        1.00        0%
stay 2              359       80%       0.25        0.53        0%
stay 4              300       67%       0.09        0.41        0%
stay 8              224       50%       0.10        0.44        0%
stay 16             149       33%       0.12        0.51        0%

places 30 s apart, mean of 50 agents over 1 simulated hour, step 0.1 s
rule           changes/h   walking   mean need   worst need   turned back
none                134      100%       0.99        1.00        6%
add 0.02            119       99%       0.99        1.00        0%
add 0.1             116       96%       0.98        1.00        0%
add 0.3             106       88%       0.83        0.98        0%
mul 1.1             116       97%       0.98        1.00        0%
mul 1.25            112       93%       0.95        1.00        0%
mul 2                98       82%       0.66        0.98        0%
commit 5            127       99%       0.99        1.00        3%
commit 10           123       99%       0.98        1.00        2%
commit 30           119       99%       0.98        1.00        0%
latch                97       81%       0.37        0.75        0%
commit 60            60       49%       0.36        0.98        0%
stay 1              116       96%       0.98        1.00        0%
stay 2              113       94%       0.96        1.00        0%
stay 4              106       88%       0.87        1.00        0%
stay 8               95       79%       0.39        0.82        0%
stay 16              78       65%       0.34        0.82        0%
```

Reading: with `none` the agent turns back in 2 % of changes (6 % at 30 s), so it does arrive; it leaves almost at once. Each
need rises about 0.01 per second and a stay removes 0.1, so keeping both down needs stays of at least a quarter of the walk
(2 s for 8 s, 7.5 s for 30 s). The `stay` rows agree.

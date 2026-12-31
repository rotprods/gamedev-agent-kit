# Level design experiments: what was run (2026-12-31)

Versions: Node v22.24.0, no packages. Linux cloud machine, no GPU, each script a few seconds. `node jump.mjs`, `node reach.mjs`
(`lib.mjs` supplies the seeded random numbers). No game engine was run: these are our own small models of a jump.

## jump.mjs: the formula against the controller

The "variable" rows use constants and update order read in the published Celeste `Player.cs` (MIT), written again here.
The game itself was not run.

```
formula v^2/(2g) with v=105, g=900: 6.13 px
variable, button held, 30 Hz       top  29.00   apex at 0.333 s   airtime 0.667 s
variable, one-tick tap, 30 Hz      top   8.00   apex at 0.133 s   airtime 0.300 s
variable, button held, 60 Hz       top  28.50   apex at 0.350 s   airtime 0.667 s
variable, one-tick tap, 60 Hz      top   7.00   apex at 0.117 s   airtime 0.267 s
variable, button held, 120 Hz      top  28.34   apex at 0.358 s   airtime 0.658 s
variable, one-tick tap, 120 Hz     top   6.56   apex at 0.117 s   airtime 0.250 s

Plain jump, v=160, g=600 (HL2 constants of the Source SDK); formula: 21.33
all gravity then move, 30 Hz       top  18.67   apex at 0.233 s   airtime 0.533 s
half, move, half, 30 Hz            top  21.33   apex at 0.267 s   airtime 0.533 s
all gravity then move, 66 Hz       top  20.14   apex at 0.258 s   airtime 0.530 s
half, move, half, 66 Hz            top  21.32   apex at 0.273 s   airtime 0.545 s
all gravity then move, 120 Hz      top  20.67   apex at 0.258 s   airtime 0.525 s
half, move, half, 120 Hz           top  21.33   apex at 0.267 s   airtime 0.533 s
```

## reach.mjs: what a wrong jump leaves unreachable

Platforms are placed within a share (`fill`) of the jump computed from the formula; each link is then tried with a jump run
tick by tick. The landing is swept between ticks. There is no coyote time, ledge grab, body width or ceiling.

An earlier version tested positions at ticks only. It reported 49 % unfinishable at fill 1.00 with the exact integrator, where
the swept test gives 2 %: most of that was our own landing rule. The 2 % left is the straight line between two ticks passing
just inside the true parabola.

```
design: height 1.2 m, apex 0.35 s, run 5 m/s; 40 platforms, 300 seeds. "fill" = share of the design jump used
fill  | real jump                  | levels that cannot be finished | platforms lost per level (mean)
1.00  | design height, 60 Hz exact |                            2% |      0.3
1.00  | design height, 60 Hz euler |                           95% |     27.6
1.00  | design height, 30 Hz euler |                          100% |     33.1
1.00  | height -5 %                |                           96% |     28.1
1.00  | height -10 %               |                          100% |     33.5
1.00  | height -20 %               |                          100% |     36.5
0.95  | design height, 60 Hz exact |                            0% |      0.0
0.95  | design height, 60 Hz euler |                           25% |      5.5
0.95  | design height, 30 Hz euler |                           94% |     25.7
0.95  | height -5 %                |                           28% |      6.4
0.95  | height -10 %               |                           96% |     27.3
0.95  | height -20 %               |                          100% |     35.3
0.90  | design height, 60 Hz exact |                            0% |      0.0
0.90  | design height, 60 Hz euler |                            0% |      0.0
0.90  | design height, 30 Hz euler |                           27% |      6.2
0.90  | height -5 %                |                            0% |      0.0
0.90  | height -10 %               |                           38% |      8.5
0.90  | height -20 %               |                          100% |     32.9
0.80  | design height, 60 Hz exact |                            0% |      0.0
0.80  | design height, 60 Hz euler |                            0% |      0.0
0.80  | design height, 30 Hz euler |                            0% |      0.0
0.80  | height -5 %                |                            0% |      0.0
0.80  | height -10 %               |                            0% |      0.0
0.80  | height -20 %               |                           42% |      9.2
```

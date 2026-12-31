# Results: adaptive music

Run on 2026-12-31. Python 3.13.18, NumPy 2.6.0, 48 kHz. No audio was played or heard. timing.py is a simulation of a
clock model, not of any engine. Each run under 15 s.

## loop.py
```text
A) no crossfade: worst case cut (half a period off), by signal
  sine 100 Hz  value jump/largest step 152.79   slope-change level   81.3 dB
  sine 1 kHz   value jump/largest step  15.26   slope-change level   41.4 dB
  sine 5 kHz   value jump/largest step   2.91   slope-change level   15.1 dB
  white noise  value jump/largest step   0.45   slope-change level   -0.4 dB
B) value matches, slope does not (cut at the mirror point of a 100 Hz sine)
  value jump/largest step  0.70   slope-change level  40.6 dB
C) crossfade length, 100 Hz sine cut half a period off (tail and head in opposite phase)
   fade ms   jump/step   slope dB   lowest 10 ms RMS dB   ms more than 6 dB down
        0      152.79       81.3        nan          0
        1        0.00       47.8        nan          0
        2        0.00       35.3        nan          0
        5        0.01       32.5        nan          0
       10        0.01       28.1       -4.1          0
       20        0.01       22.4      -10.1          9
       50        0.01       15.4      -18.0         23
      200        0.01        6.9      -29.5         91
D) the same on noise
        0        0.45       -0.4        nan
        1        0.04       -7.0        nan
        5        0.04       -6.7        nan
       50        0.04       -6.6       -3.4
      200        0.04       -6.5       -3.0
E) control: cut on a whole period, no fade
  value jump/largest step  0.01   slope-change level  -0.0 dB
```

## fades.py
```text
noise pairs, 100 ms windows: dip / bump in dB
  same signal (r=1)   linear:    -0.2 /  0.2  equal-power:     0.2 /  3.1
  r=0.5               linear:    -1.4 /  0.0  equal-power:     0.1 /  1.9
  unrelated (r=0)     linear:    -3.1 / -0.1  equal-power:    -0.2 /  0.2
  inverted (r=-1)     linear:   -36.9 / -0.1  equal-power:   -36.0 / -0.1
same test, other window (is the dip an effect of the window?) unrelated noise, linear:
     20 ms window: dip  -3.5 dB
    400 ms window: dip  -3.0 dB
   1000 ms window: dip  -2.9 dB
tonal pairs, 100 ms windows, 200 random start phases: range of the dip in dB
  C chord -> F chord             linear       best   -3.0  median   -3.2  worst   -3.3
  C chord -> F chord             equal-power  best   -0.2  median   -0.2  worst   -0.3
  C chord -> C chord, new take   linear       best   -0.2  median   -3.3  worst  -13.6
  C chord -> C chord, new take   equal-power  best    0.2  median   -0.2  worst  -13.7
unrelated layers at equal level: RMS above one layer (peaks not measured)
  2 layers: RMS +3.0 dB (10*log10 k = 3.0)
  4 layers: RMS +6.0 dB (10*log10 k = 6.0)
  8 layers: RMS +9.0 dB (10*log10 k = 9.0)
```

## timing.py
```text
60 fps, mix block 512 (10.7 ms), no stalls
  polled each frame                                    mean  13.67 ms  p99  25.67  max  28.00
    frame delay alone                                  mean   8.25 ms  p99  17.31  max  18.53
  scheduled 100 ms ahead                               mean   0.00 ms  p99   0.00  max   0.00
60 fps, mix block 1024 (21.3 ms), no stalls
  polled each frame                                    mean  19.41 ms  p99  35.34  max  37.00
    frame delay alone                                  mean   8.44 ms  p99  17.03  max  18.98
  scheduled 100 ms ahead                               mean   0.00 ms  p99   0.00  max   0.00
30 fps, mix block 512 (10.7 ms), no stalls
  polled each frame                                    mean  21.87 ms  p99  42.00  max  43.67
    frame delay alone                                  mean  16.61 ms  p99  33.23  max  35.90
  scheduled 100 ms ahead                               mean   0.00 ms  p99   0.00  max   0.00
30 fps, mix block 1024 (21.3 ms), no stalls
  polled each frame                                    mean  27.61 ms  p99  51.67  max  54.67
    frame delay alone                                  mean  16.71 ms  p99  33.08  max  35.47
  scheduled 100 ms ahead                               mean   0.00 ms  p99   0.00  max   0.00
60 fps, block 1024, 2 % of frames stall 150 ms
  polled each frame                                    mean  28.91 ms  p99 151.01  max 164.00
  scheduled 50 ms ahead                                mean   6.73 ms  p99  94.01  max 118.00
    late starts: 125 of 999
  scheduled 100 ms ahead                               mean   2.32 ms  p99  55.39  max  70.00
    late starts: 71 of 999
  scheduled 200 ms ahead                               mean   0.00 ms  p99   0.00  max   0.00
    late starts: 0 of 999
drift: next bar counted from the real start instead of from the song clock (60 fps, block 1024)
  after   1 bars:    23.7 ms behind the grid
  after  10 bars:   215.3 ms behind the grid
  after 100 bars:  2110.7 ms behind the grid
float32 seconds: step between two values after 1 min / 1 h: 0.18 / 11.7 samples
```

## What else could explain each number

| Result | Other explanation | Test | Outcome |
|---|---|---|---|
| A cut clicks 153 times the normal step | Chosen signal and phase | 1 kHz, 5 kHz, noise; whole-period control | Falls to 15, 2.9, 0.45; control 0.01. The number belongs to low tones cut on a crest |
| Value matches, no click | The meter only looks at values | B: mirror cut | Value test passes it; second difference is 40 dB over the loop's own |
| The high dB values | Ratio against a very smooth sine | noise, control | It is a detector, not a loudness: no claim about hearing |
| Longer fade, deeper dip (C) | 10 ms window fitting inside the null | time more than 6 dB down | The null is total at any length; what grows is how long it lasts (about 0.46 of the fade) |
| Linear fade dips 3 dB on unrelated signals | Window length | 20, 400, 1000 ms; r = 1, 0.5, 0, -1 | -3.5 to -2.9 dB; follows r, as the formula ga^2 + gb^2 + 2 r ga gb says |
| Same chord, new take | One lucky phase | 200 random phases | From -0.2 to -13.6 dB. Pitches are exactly equal here; real takes drift, so this is a worst-case model |
| 1 ms fade gives 0.00 | True by construction | the fade starts from the samples after the loop end | It shows the recipe, and it needs material past the end |
| Scheduled changes err 0.00 ms | The model grants sample-exact starts | by construction | It is the model's assumption; only the polled errors and late starts carry information |
| 200 ms look-ahead has no late start | Stall set to 150 ms | 50 and 100 ms | Late 125 and 71 of 999: the rule is look-ahead longer than the longest stall plus one block |

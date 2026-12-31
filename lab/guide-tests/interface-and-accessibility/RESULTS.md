# Results: interface and accessibility

Run on 2026-12-31. Python 3.13.18, NumPy 2.6.0, Pillow 13.0.0, colorspacious 1.1.2, DaltonLens 0.1.5, font DejaVu Sans. No GPU, each under 5 s.

## contrast.py
```text
% of glyph pixels under 4.5:1, over 120 frames
outline 0px, ring 1: min  53.9  mean  63.9  max  72.2
outline 1px, ring 1: min   6.4  mean   9.0  max  11.5
outline 2px, ring 1: min   0.0  mean   0.0  max   0.0
outline 3px, ring 1: min   0.0  mean   0.0  max   0.0
same 2px outline, other choices of the meter:
  ring 2: min   2.5  mean   3.9  max   5.2
  ring 3: min  33.8  mean  39.3  max  46.5
  ring 4: min  59.8  mean  67.0  max  75.1
  ring 1, core >= 0.25: min  19.3  mean  19.3  max  19.3
  ring 1, core >= 0.9: min   0.0  mean   0.0  max   0.0
  ring 1, core >= 1.0: min   0.0  mean   0.0  max   0.0
no outline, core >= 1.0: min  36.1  mean  53.3  max  71.8
fully covered pixels only (core >= 1.0), no anti-aliased edge pixels:
  outline 1px: min   0.0  mean   0.0  max   0.0
  alpha 0.55 sRGB blend: min   0.0  mean   0.0  max   0.0
  alpha 0.70 sRGB blend: min   0.0  mean   0.0  max   0.0
  alpha 0.55 linear blend: min  10.9  mean  24.3  max  40.1
  alpha 0.70 linear blend: min   1.7  mean  10.6  max  22.4
  alpha 0.83 linear blend: min   0.0  mean   0.0  max   0.0
no outline, 48px font:   min  63.1  mean  68.9  max  76.6
plate (black, no outline), ring 1:
  alpha 0.30 sRGB blend:   min  28.8  mean  38.5  max  50.7
  alpha 0.30 linear blend: min  43.0  mean  52.3  max  62.3
  alpha 0.55 sRGB blend:   min   4.6  mean   8.9  max  14.3
  alpha 0.55 linear blend: min  27.0  mean  37.4  max  49.6
  alpha 0.70 sRGB blend:   min   0.2  mean   1.4  max   3.4
  alpha 0.70 linear blend: min  13.3  mean  23.7  max  35.6
  alpha 0.83 sRGB blend:   min   0.0  mean   0.0  max   0.0
  alpha 0.83 linear blend: min   3.7  mean   8.0  max  13.5
other random backgrounds (seeds 2,3,4), mean share:
  seed 2: none 64.6  1px 9.3  2px 0.0
  seed 3: none 64.6  1px 9.0  2px 0.0
  seed 4: none 70.3  1px 10.2  2px 0.0
smallest black plate alpha for white text on a WHITE background (formula, no pixels):
  sRGB blend 0.535   linear blend 0.817
```

## flash.py
```text
square 2 Hz at 60 fps                        reference  2 pass   frame-to-frame  2 pass
square 3 Hz at 60 fps                        reference  3 pass   frame-to-frame  3 pass
square 4 Hz at 60 fps                        reference  4 FAIL   frame-to-frame  4 FAIL
square 5 Hz at 60 fps                        reference  5 FAIL   frame-to-frame  5 FAIL
square 5 Hz, step 0.09                       reference  0 pass   frame-to-frame  0 pass
square 5 Hz, 0.85<->1.0 (both >= 0.8)        reference  0 pass   frame-to-frame  0 pass
smooth triangle 5 Hz at 60 fps               reference  5 FAIL   frame-to-frame  0 pass
smooth triangle 5 Hz at 240 fps              reference  5 FAIL   frame-to-frame  0 pass
capture rate, flicker drawn at 60 fps:
  30 Hz, all 60 fps                          reference 30 FAIL   frame-to-frame 30 FAIL
  30 Hz, every 2nd frame (30 fps)            reference  0 pass   frame-to-frame  0 pass
  30 Hz, every 3rd frame (20 fps)            reference 10 FAIL   frame-to-frame 10 FAIL
  30 Hz, every 4th (15 fps)                  reference  0 pass   frame-to-frame  0 pass
area limit 21824 px (of a 341x256 window)
  flashing square 140px:  2.5 % of the screen, 19600 px in the worst window -> under
  flashing square 160px:  3.3 % of the screen, 25600 px in the worst window -> over
  flashing square 250px:  7.9 % of the screen, 62500 px in the worst window -> over
```

## cvd.py
```text

CAM02-UCS + Machado2009: smallest difference (pair)
  naive-6      normal  23.4 | protan   7.9 (1,5) | deutan   6.0 (0,1) | tritan  10.0 (1,2)
  okabe-ito-6  normal  20.8 | protan  20.0 (0,3) | deutan  15.2 (0,5) | tritan  11.7 (2,4)

CAM02-UCS + Brettel1997: smallest difference (pair)
  naive-6      normal  23.4 | protan   8.0 (1,5) | deutan   6.5 (0,1) | tritan   8.1 (1,2)
  okabe-ito-6  normal  20.8 | protan  20.0 (2,5) | deutan  15.3 (0,5) | tritan  11.7 (2,4)

CIE76 + Machado2009: smallest difference (pair)
  naive-6      normal  41.9 | protan  21.3 (1,5) | deutan  14.8 (0,1) | tritan  16.6 (1,2)
  okabe-ito-6  normal  26.4 | protan  24.7 (0,3) | deutan  17.0 (0,3) | tritan  16.1 (1,2)

CIE76 + Brettel1997: smallest difference (pair)
  naive-6      normal  41.9 | protan  21.7 (1,5) | deutan  15.8 (0,1) | tritan  13.7 (1,2)
  okabe-ito-6  normal  26.4 | protan  22.4 (0,3) | deutan  17.0 (0,3) | tritan  11.3 (2,4)

severity sweep, Machado + CAM02-UCS, smallest difference over the 3 kinds
  naive-6      30:18.1 50:16.4 70:10.0 90:5.8 100:6.0
  okabe-ito-6  30:17.4 50:16.5 70:15.7 90:14.8 100:11.7
```

## What else could explain each number

| Experiment | Other explanation | Test run | Outcome |
|---|---|---|---|
| contrast: 2 px outline gives 0 % | The meter looks only at the outline | ring 2, 3, 4 px | Yes: 4 %, 39 %, 67 %. For a solid pixel the 0 % is true by construction: its neighbour is the outline |
| contrast | Anti-aliased edge pixels decide it | core threshold 0.25, 0.9, 1.0 | Yes. Solid pixels only: 53 % with nothing, 0 % with a 1 px outline (not 9 %). Plates then match the formula: sRGB 0.55 and linear 0.83 give 0 %. At 0.25, 19.3 % fail with a 2 px outline, from the edge alone |
| contrast | It is this one background | seeds 2, 3, 4 | See the output above: the share moves, the order stays |
| contrast: plate alpha | Pixel meter error | closed formula on white | 0.535 (sRGB blend) and 0.817 (linear blend) |
| flash: frame-to-frame misses a fade | Frame rate too high | 60 and 240 fps | Missed at both |
| flash: 30 fps capture passes a 30 Hz flicker | Checker fault | same frames at 60 fps | Fails there: the capture aliased it away |
| cvd: one palette is better | Choice of simulator or colour metric | 2 simulators x 2 metrics | With CIE76 and Brettel 1997 the overall worst flips (11.3 against 13.7). Only tritan flips |

The meter counts only glyph pixels that touch a pixel with no text on it: 1231 of 1954 at threshold 0.5, 294 of 984 solid.
The share without outline follows the background: 54 % of its pixels are too light for white text.

Limits: grey backgrounds and grey text; full-field or one-square flashes; red flashes not coded; no real screen, no viewing
distance, no player with low vision or colour blindness.

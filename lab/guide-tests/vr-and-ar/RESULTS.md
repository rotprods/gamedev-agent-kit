# Results

Run 2026-12-31, Python 3.13.18, Linux x86_64. Pure geometry and synthetic images: no headset, no GPU, no person.

## angles.py
```
$ python3 angles.py
## 1. pixels per degree of the eye image (the app's render target, before lens distortion)
width hfov  width/hfov  centre  edge(10 deg inside)
 1440   90        16.0    12.6    18.7
 1832   90        20.4    16.0    23.8
 2064   90        22.9    18.0    26.8
 2064  110        18.8    12.6    25.2
 3660  100        36.6    26.8    45.7

## 2. text: height of a letter in pixels (centre) and in mm, by visual angle
0.35 deg  1440/90:  4.4 px  2064/90:  6.3 px  | 0.5 m:  3.1 mm  1 m:  6.1 mm  2 m: 12.2 mm
 0.6 deg  1440/90:  7.5 px  2064/90: 10.8 px  | 0.5 m:  5.2 mm  1 m: 10.5 mm  2 m: 20.9 mm
 1.0 deg  1440/90: 12.6 px  2064/90: 18.0 px  | 0.5 m:  8.7 mm  1 m: 17.5 mm  2 m: 34.9 mm
 1.5 deg  1440/90: 18.8 px  2064/90: 27.0 px  | 0.5 m: 13.1 mm  1 m: 26.2 mm  2 m: 52.4 mm

## 3. flat impostor: eye image 2064 px / 90 deg, eyes 63 mm apart, 18.0 px per degree
check, projection against formula (px): [(1, 21.672, 21.672), (5, 1.182, 1.182), (20, 0.079, 0.079)]
depth of object | distance from which the depth is under 1 px / 0.5 px
                | between the eyes      | head moved 10 cm       | head moved 30 cm
  0.1 m          |   2.5 m /   3.6 m |   3.2 m /   4.5 m |   5.5 m /   7.8 m
  0.5 m          |   5.5 m /   7.8 m |   6.9 m /   9.9 m |  12.2 m /  17.3 m
  2.0 m          |  10.4 m /  15.2 m |  13.4 m /  19.3 m |  23.9 m /  34.2 m
  5.0 m          |  15.7 m /  23.1 m |  20.4 m /  29.7 m |  36.9 m /  53.2 m

## 4. one missed frame: the old image is shown again
Hz  period_ms  head 60 deg/s  200 deg/s   object 1 m/s at 2 m (rotation-only reprojection leaves this)
 72     13.89      0.83 deg    2.78 deg   0.40 deg = 7.2 px
 90     11.11      0.67 deg    2.22 deg   0.32 deg = 5.7 px
120      8.33      0.50 deg    1.67 deg   0.24 deg = 4.3 px
a head turning 200 deg/s at 90 Hz without reprojection is off by 40 px
```
## small_text.py
```
$ python3 small_text.py
share of letters read right (10 look-alike letters, 200 trials, chance 0.10)
A: references always 4x4 samples, never resampled.  B: references made the same way as the letters.
height_px | A 1 sample | A 4x4 | A 4x4+resample | B 1 sample | B 4x4 | B 4x4+resample
        4 |  0.440 |  0.935 |  0.475 |  0.505 |  0.985 |  0.825
        5 |  0.695 |  1.000 |  0.580 |  0.710 |  0.995 |  0.965
        6 |  0.810 |  1.000 |  0.720 |  0.765 |  0.995 |  0.995
        7 |  1.000 |  1.000 |  0.805 |  1.000 |  1.000 |  1.000
        8 |  1.000 |  1.000 |  0.920 |  1.000 |  1.000 |  1.000
        9 |  1.000 |  1.000 |  0.945 |  1.000 |  1.000 |  1.000
       10 |  1.000 |  1.000 |  0.970 |  1.000 |  1.000 |  1.000
       12 |  1.000 |  1.000 |  1.000 |  1.000 |  1.000 |  1.000
```

Column A was the first version of this test. Its references did not get the second resampling, so letters were
shifted and blurred against sharp, unshifted references. Its 9 to 12 px figures were an effect of the test.
Column B is the fair comparison. Both are machine readers with no noise: not a size for people.

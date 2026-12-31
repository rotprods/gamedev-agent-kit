# A person up close: skin, age, water, breath, hair, hands and small motion

What a close shot needs after the head is good: see [a believable person](digital-people.md) and
[likeness and soft parts](likeness-and-soft-parts.md) first.

**How far to trust it.** All of this was **read** in the source of three projects, not run by us:
[nobody](https://github.com/EddizEge/nobody) (one face, tuned largely to its own target pictures),
[Photohuman](https://github.com/super3/photohuman) (tuned to one head template) and
[nanolize](https://github.com/NVlabs/nanolize) (Blender generators; its hand is marked experimental and not checked by eye).
"Its author reports" is their measurement, **computed** is our arithmetic, **idea** is untried.

## Decide first

First, how near is the closest shot? Render one crop at that size: it decides which steps you need.

**Short of time:** steps 1, 6 (acceptance numbers) and 7 (breathing, weight shift).

## 1. Pores and fine skin

1. **Vary everything.** Its author reports that bumps of one size and strength fail blind tests: they look like sand. Vary
   strength 0.42 to 1.22 by noise about 4 and 9 mm wide, vary size on 10 mm, stretch into lines on 7 mm, add 1 cm flat and rough
   patches.
2. **Cheap pores (Blender).** Two 3D Voronoi edge patterns at 2600 and 1100 cells per metre, 0.06 mm deep, looked up by the rest
   position, so pose does not slide them.
3. **Better pores.** Scatter blue noise (random points with a minimum spacing), measuring distance as `sqrt(x²/a + y²·a)`: `x`
   along the skin's tension line, `y` across, so spacing along is `a` times that across (computed). Diameter in mm:
   `clamp(mean × exp(0.53·n + noise), 0.085, 0.66)`, `n` a standard normal number, `mean` chosen per region.
4. **Join them.** Micro grooves are edges between neighbouring points of that whole scatter (keep an edge if no third point lies
   in the circle on it). Only some points, thinned by the region's pore density, become visible pores of that diameter. Or use
   Voronoi borders where each edge has its own strength, `0.08 + 0.92·r²` (`r` random 0 to 1), in three cell sizes, 0.7, 1.15
   and 1.95 mm, mixed by region. Equal edges read as reptile scales.
5. **Portrait distance.** Pores vanish in mipmaps and skin turns waxy. Photohuman scales fine slope from 1 to 2.8 as a pixel
   grows from 0.12 to 0.34 mm of skin, and fades the pore tiles from 0.9 to 1.5 mm. Turn this off when you bake maps for export.

Check: no period in a cheek crop (autocorrelation), no identical polygons, A/B against a photo without labels.

## 2. Wrinkles and age

**One groove.** `x` = distance to its line, `w` = width, both in mm; `p` = shape exponent (the source uses 1 to 2, often 1.3);
`d` = its depth in mm.

```
P(x) = 0.78·exp(-(sqrt(x² + 0.0036·w²) · 3/w)^p) + 0.22·exp(-x² / (0.8·w²))
keep = product over all grooves of (1 - min(0.95, d·P(x) / 1.7))
height_mm = -1.7·(1 - keep) + bulges          bulge: 0.12·d·exp(-((x - 1.25·w) / (0.6·w))²)
```

The product stops a double pit where lines cross (computed: two equal 1 mm grooves cross about 1.4 to 1.5 times as deep as one).

- **Break long furrows** into pieces of 25 to 53 mm. Each starts 4 to 8 mm before the last ends, 0.7 to 1.9 mm aside, sides
  alternating, depth × 0.85 to 1.15, ends tapered. Add short branches at 0.22 to 0.47 rad.
- **Fine lines** of one direction: phasor noise (wave fields summed, then sharpened by their phase). Keep spacing and depth
  uneven; regular under-eye lines read as worms.
- **Neck** is crepe, not forehead. Sum warped noise waves at 0.9, 1.35 and 2.15 mm along one direction (weights 0.7, 0.8, 0.42),
  soften `v/(1+0.7·|v|)`, shape `v - 0.45·|v| + 0.09` (wide crests, narrow troughs). Height is 0.125 mm times that,
  plus 0.15 mm times a 3.6 mm wave that is not shaped. Tint troughs redder and darker.

**Lines arrive by region, not by one slider.** The author's choice, not measured data:

| Region | Age lines start | Region | Age lines start |
|---|---|---|---|
| Lips | 12 | Nose bridge | 42 |
| Between brows | 26 | Cheek bone, chin, neck, temple | 44 |
| Crow's feet | 29 | Cheek | 46 |
| Forehead, under eye | 31, 32 | Upper lip | 50 |
| Beside the nose | 34 | | |

Spread single lines 8 years either side, never below 16. Do not add age paint on top of one adult's colour map: its spots ghost on
a child. Paint each age, mix only the two nearest, keep moles, and let spots appear one by one, strongest first. Check ages 28,
35 and 45: brow and crow's feet lead. Behaviour by age: [likeness and soft parts](likeness-and-soft-parts.md).

## 3. Hair and beard that match a photo

**Style.** Grow a thin copy of each candidate (5 to 16 % of the hairs, drawn wider) and render its coverage from the photo camera.

```
score = sum(w·|D - T|) / sum(w·max(D, T))          lower is better
```

`D` drawn coverage 0 to 1, `T` the photo's hair mask, `w` 1.5 over the face, 0.35 to 0.55 below the chin, 0.15 on clipped sides.
Tune the best 3 one slider at a time; keep a step only if it gains 0.001. Stop after a fixed number of tries, not seconds, or a
slow machine gets another result. Check: render a known style and see the search return it.

**Colour.** Do not pick it from the photo. Search the sliders through your own hair colour formula, on pixels between the 42nd and
86th brightness percentile, then correct the bias with a table measured on renders of known values (the source: melanin read
0.68 means 0.74). Absorption from melanin `m` (0 platinum, 0.6 brown, 1 black) and redness `red` (0 to 1):

```
eu = 5.2·m^3.3        ph = 0.9·red²·(1.2 - 0.5·m)        var = exp((rand - 0.5)·vary·2.6)
absorption = eu·(0.419, 0.697, 1.37)·var + ph·(0.187, 0.4, 1.05)·(1 + var)/2 + (0.0108, 0.0114, 0.0132)   for R, G, B
```

`rand` is 0 to 1 per strand, `vary` is 0.8 × a 0 to 1 slider. **Grey:** when one strand stands for several, mix the visible colours
`exp(-sqrt(absorption)·5.89)` and convert back. Thinning the pigment turns hair ginger.

**Beard density.** `c` = share of skin that hair hides there, read from the photo. `width` and `length` (visible, at least 0.3)
in cm.

```
hairs per cm² = -ln(1 - 0.97·c^1.25) × 0.59 / (width × 1.35 × length)
```

Example (computed): c 0.5, width 0.01, length 0.5 gives 46. Put up to 4 times more in the first row under the upper edge.
Shadow is dark but smooth, hair is dark and streaked: count both cheeks, or side light paints a beard.

**Also.** Store strand points in the frame of their skin triangle, lashes in the head frame on the eyeball. For dark gaps between
locks, darken each point by the amount of hair outside it. Photohuman's lashes: 270 upper (5 to 8.2 mm), 90 lower (2.4 to 4 mm),
35 % much shorter, neighbours aiming at one tip, none by the tear duct. That is far more than the other source's man
([a believable person](digital-people.md)).

## 4. Drops and sweat

Where and when sweat starts: [a believable person](digital-people.md). Film and sliding:
[likeness and soft parts](likeness-and-soft-parts.md).

- **Draw beads flatter than you simulate them.** The source keeps volume from a 65° cap but draws 17 to 30° when small, 23 to 35°
  on oily skin, up to 45° from 0.25 to 1.8 mm³, and 42 to 55° for a few large ones that must catch a lamp. For the same volume
  `V`:

```
h = tan(θ/2)     k = π·h·(3 + h²)/6     r_drawn = (V / k)^(1/3)      θ contact angle, r radius on the skin
```

  `r_drawn` is 1.69 times the 65° radius at 17°, and 1.30 times at 35° (computed). Stretch outlines 1.0 to 1.37, wobble them
  7 to 15 %, sink the edge into the film.
- **A larger standing drop** of water keeps about 65°, with an uneven outline and a lower edge that is wider and steeper.
- **Light:** bend the view ray with index 1.334, put a bright crescent on the side away from the lamp, a dark rim round it and a
  soft shadow. The crescent moves with the lamp.
- **Small drops** of 1 to 2 px radius turn into black dots. Blend their normal to the skin's by
  `mix(0.1, 1, smoothstep(2, 6, radius_px))` and keep any ring no darker than 0.63 of the skin.
- **A trail** is a faint band 3 to 4 mm wide, about 3 L* darker, with broken glints fading in 2.5 s. A thin line reads as a hair.

## 5. Breath in cold air

Fog is the water that the mixed air cannot hold, so compute it. Saturation in g/m³ at `T` °C:

```
sat(T) = 216.7 · 6.112 · exp(17.62·T / (243.12 + T)) / (273.15 + T)
w = p·0.95·sat(34) + (1-p)·0.75·sat(Ta)        T = Ta + p·(34 - Ta)
solve for L:   w - L = sat(T + 2·L)            L = fog water, 0 if w <= sat(T)
```

`p` share of breath in the mix, `Ta` air temperature (assumed 75 % humid). Solve by bisection, table 32 shares. Fade it out below
share 0.05 to 0.16 and above 0.7 to 0.95, so lips and thin edge stay clear. The source draws nothing above 11 °C; the formula
alone still gives thin fog at 12 to 15 °C (computed).

Plume: two nostril paths forward and down, one mouth path forward; a puff every 72 ms, life 1.4 s, 20 per path, exit 1.35 m/s,
extinction 3.0 m²/g, optical depth at most 0.5. Check: at 0 °C one breath is gone in about 1.4 s.

## 6. Hands that hold things

First pose and checks: [hands and first person](first-person-and-characters.md). Then:

**Refuse a bad hand by numbers** (at rest; they can refuse, never accept):

| Part | Value |
|---|---|
| Middle finger / hand length | 0.46; index, ring, little are 0.87, 0.94, 0.66 of middle |
| Thumb base bone / hand length | 0.24 (0.21 to 0.29); 0.6 or more of the ball's skin follows the thumb |
| Thumb free part / index | 0.80 (0.60 to 0.95); 2.2 to 2.9 times as long as wide, fingers 3.6 or more |
| Finger (not thumb) width at last joint, at nail / at its middle joint | 0.85 to 1.0, 0.80 to 0.95 |

**Fit the grip.** Pick pinch, tripod, power, flat, point or rest, against a simple solid. Choose the wrist first (scan roll every
15°, then 3°, for the easiest arm). Close each finger in 0.02 steps toward a closed pose and bisect at first contact. If the thumb
ends in air, search its 4 joint angles. A stronger way is least squares over joints plus a small hand move: touch at 0.5 mm,
then press 1.5 mm, restart from several wrist turns.

**Accept** a grip when contact error is under 0.3 mm, nothing is inside beyond the press plus what soft flesh may give (0.3 mm
pinch, 1 mm power, 3 mm flat hand), each pad on a flat face touches at least 30 mm², and the thumb opens 10 to 50°. Flatten pad
skin onto the object after animation, only within 3 mm of it. Each frame: solve the contacts again (damped least squares), then
**read the error back** from the finished animation; above 1 mm shows.

**Skin of the hand**, from joint positions: tendons +0.24 mm, veins +0.30 mm, palm creases -0.32 to -0.38 mm, knuckle folds 1.9 mm
apart on the back only, red knuckles and tips, paler palm (more on dark skin). Full rings round a finger read as wood grain.

**Export.** 8-bit skin weights leave dents in a bent hand: write 16-bit, and let each finger bone hand to the next within 1 cm.
Check: make a fist after import.

## 7. Small life in the motion

Keyed motion is correct and dead. Add these **on a copy** of the action (nanolize's values):

| Layer | Rule |
|---|---|
| Weight shift | body follows 10 % of the hand's travel, 0.12 s early, at most about 3 cm (tanh), sinking 18 % of it |
| Anticipation | 12 % of the move in the opposite direction, 0.18 s ahead, only from stillness |
| Follow through | spring `4.5/(1 + 0.25·link)` Hz (`link` = place in the chain), damping 0.55 |
| Breathing | 14 per minute, `sin(a + 0.45·sin a)`, `a = 2π·14·t/60`; chest tips 0.6°, rises 1.5 mm, no scaling; held in effort |
| Hand corrections | 1.2 mm and 0.8° at 0.31, 0.83 and 1.9 Hz, and 0.4 regrips per second |

**Cloth** follows on a spring (2.2 Hz, damping 0.35, at most 15 mm). For simulated cloth, Photohuman keeps only its offset from
the skinned pose, so at rest it costs nothing. See [clothes and rigs](clothes-and-rigs.md).

Check: compare with and without; held contacts stay under 1 mm. Head, gaze and posture:
[a believable person](digital-people.md).

## Not done

Nothing here was built or rendered by us, and no cost was measured. Other skin tones were not judged.

[Sources, one by one](../sources/README.md)

# Car paint and sun shadows

How to make a car look painted, and how wide the edge of a shadow should be.

**How far to trust it.** **Measured** means run by us on a Mac: a rounded block and a flat slab in Blender 5.3.1
with Cycles, and one car in Three.js r188 on an Apple M1. **Read** means taken from the documents at the end. Unreal, Unity, Godot, phones and
WebGPU were not tried, and no real paint was measured.

## Paint has two layers

Below, coloured metal, fairly rough, with flakes: it gives the wide soft glow. Above, a smooth clear layer: it gives the
sharp reflection. You need both.

| Parameter | Start with | From |
|---|---|---|
| Metal of the base | 0.9 to 1 | examples of Three.js |
| Roughness of the base | 0.45 to 0.5 | those examples, and our test |
| Coat | 1, or 0 where there is no lacquer | read |
| Roughness of the coat | 0.03 | example of Three.js |
| Refraction index of the coat | 1.5 | glTF and Filament |
| Strength of the flakes in the normal (scale of the x and y of their normal map) | 0.15 | example of Three.js |

These are places to start, not measures of real paint.

## Order of work

1. Give it something to reflect: a sky and a street, or long strips of light. Without them a coat shows nothing.
2. Put a mirror material on the body. Dents and bad normals show there. Fix the mesh, not the paint.
3. Set the base without a coat until the glow and the colour are right.
4. Turn on the coat. The edge of one reflected lamp must be sharp and unbroken.
5. Add the flakes to the **normal of the base only**. Leave the normal of the coat smooth.
6. Use mipmaps on the flakes.
7. Dirt and scratches go last. Dust covers the coat: lower the coat and raise the roughness there.

## What we measured

**Flakes must not reach the coat.** With flakes in the base only, a reflected lamp stays a clean strip. In both layers, it
breaks into white dots. We saw it in Blender and in Three.js. Judge it by eye or by the grain, not by the peak brightness: that
fell 27 % in Blender and did not change in Three.js.

**Mipmaps are enough against sparkle.** Change of each paint pixel when a far camera moves less than one pixel, in Three.js
without antialiasing. The mipmaps had anisotropic filtering of 16:

| Paint | Change |
|---|---|
| Coat, no flakes | 2.2 % |
| Flakes in the base, with mipmaps | 2.2 % |
| Flakes in both layers, with mipmaps | 2.3 % |
| Flakes in the base, no mipmaps | 7.0 % |
| Flakes in both layers, no mipmaps | 14.1 % |

Flakes made with noise inside the shader have no mipmaps. Those need to fade with distance (not tried).

**The coat is cheap for one car.** GPU milliseconds of the paint alone, at 3840 x 2160 with 59 % of the screen painted:

| Material | 1 light | 4 lights |
|---|---|---|
| Flat colour, as a control | 0.50 | 0.51 |
| Metal base | 3.01 | 4.23 |
| Base and coat | 3.80 | 5.54 |
| Base, coat and flakes in the base | 4.57 | 6.42 |
| Flakes in both layers | 5.21 | 7.05 |

The coat costs about 0.16 ms for each million painted pixels with one light. For one car at a normal distance in 1080p, that
is less than 0.1 ms (calculated). It matters when the car fills the screen.

## In each program (read, except Three.js)

| Program | How |
|---|---|
| Three.js | `MeshPhysicalMaterial`: `clearcoat`, `clearcoatRoughness`, `normalMap` for the flakes. `clearcoatNormalMap` is apart. `FlakesTexture` is in the addons |
| glTF | the coat has its own normal. If it is missing, the coat uses the normal of the mesh, which is what paint wants. The coat is 0 unless the file gives it a value |
| Unreal | shading model Clear Coat. The input Normal is the coat. For the base, turn on Clear Coat Enable Second Normal in the project and connect ClearCoatBottomNormal |
| Unity HDRP | Coat Mask in Lit, or StackLit |

Two programs may not match: some darken the base under the coat and others do not.

## The edge of a sun shadow

The sun is about 0.53 degrees wide. So the blur is `2 x distance x tan(angle / 2)`: **about 9 mm for each metre** between the
object and its shadow. Measured in Cycles:

| Angle of the sun | 0.5 m | 1 m | 3 m |
|---|---|---|---|
| 0.53 degrees, rendered | 4.6 mm | 9.3 mm | 27.7 mm |
| 0.53 degrees, formula | 4.6 mm | 9.3 mm | 27.8 mm |
| 5 degrees, rendered | 44 mm | 87 mm | 259 mm |

These are full widths, from where the shadow starts to lighten to full light. If you measure from 10 % to 90 % of the light, divide by 0.687.

Use it as a test of your engine. Put a post in the scene, and measure the blur at the **sides** of its shadow, near the foot and
near the top. The distance is along the ray of the sun, not the height of the post. If both are equal, you are looking at a fixed filter and not at the size of the sun. Under haze or cloud, make the source wider on
purpose. This says nothing about how an engine gets there, or what it costs.

## Check

- [ ] Coat off and on, same camera: the wide glow stays and a sharp reflection appears
- [ ] The edge of one reflected lamp is unbroken
- [ ] The normal of the base and the normal of the coat are two inputs
- [ ] A slow pan at the real distance does not sparkle
- [ ] Glass, rubber and bare metal do not use the paint
- [ ] The shadow is sharp at the contact and softer far from it

## When it looks wrong

| You see | Likely cause |
|---|---|
| Coloured plastic | no metal in the base, or only one highlight |
| Glitter | flakes in the coat, too large or too strong |
| Black sides | nothing to reflect |
| Reflections that swim along the door | the mesh or its normals |

## Sources

- [Clear coat in glTF](https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Khronos/KHR_materials_clearcoat) and
  [Filament](https://google.github.io/filament/Filament.md.html)
- Examples of Three.js: [car](https://threejs.org/examples/webgl_materials_car.html) and
  [clear coat](https://threejs.org/examples/webgl_materials_physical_clearcoat.html)
- [Two normals in the clear coat of Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-dual-normals-with-clear-coat-in-unreal-engine)

The car, the test scenes and the renders are not in this repository.

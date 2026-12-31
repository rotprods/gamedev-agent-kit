# amirmushichge/blender-cinematic-loops

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Small, careful loop, camera and render-safety scripts; no licence.

| | |
|---|---|
| Repository | [amirmushichge/blender-cinematic-loops](https://github.com/amirmushichge/blender-cinematic-loops), commit `917a4d72e6` |
| Licence | no licence file seen: learn the idea only |
| Verdict | **learn**: take the ideas, not the code |
| Read | all of it: 39 of 38 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["direction rules"]
  n1["production notes"]
  n2["finishing notes"]
  n3["example scene"]
  n4["motion helpers"]
  n5["resumable renderer"]
  n6["movie checker"]
  n7["reference shot"]
  n0 -->|configures| n1
  n3 -->|calls| n4
  n3 -->|feeds| n5
  n5 -->|feeds| n6
  n0 -->|configures| n2
  n7 -->|feeds| n0
```

- **direction rules**: shot, loop and delivery process (`skills/blender-cinematic-loops/SKILL.md`)
- **production notes**: commands and batch rules (`skills/blender-cinematic-loops/references/production.md`)
- **finishing notes**: wipes, tracking, audio (`skills/blender-cinematic-loops/references/finishing.md`)
- **example scene**: gimbal rings, three softboxes (`skills/blender-cinematic-loops/scripts/studio.py`)
- **motion helpers**: phases, ease, camera keys, anchor (`skills/blender-cinematic-loops/scripts/motion.py`)
- **resumable renderer**: hash manifest per frame (`skills/blender-cinematic-loops/scripts/render_frames.py`)
- **movie checker**: decode, timestamps, seam (`skills/blender-cinematic-loops/scripts/check_movie.py`)
- **reference shot**: undertow timing (`skills/blender-cinematic-loops/references/undertow.md`)

## What we took from it

### Seam check with a number: compare the wrap step with its neighbours

Decode to 96x96 grey with area filtering. join = mean absolute difference of last and first frame; nearby = 5 adjacent differences before and 5 after the wrap. Flag if join > max(1, 2 x max(nearby)); also report identical ends (join 0), which means a duplicated frame. [`check_movie.py:66`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/scripts/check_movie.py#L66)

- Solves: Automatic detection of a jump or a repeated frame in a loop.
- Check: Run on a clip exported with F..F+N (one extra frame): join is 0.

### Resumable rendering that cannot mix two versions of a scene

Write render.json with the .blend SHA-256, Blender version, script hash, scale, samples, device and a tag for external caches; stop if it differs. Render each frame to a pending_ name, check the PNG signature and IEND end chunk, rename, then write a .sha256 sidecar; on restart skip only frames whose hash matches. [`render_frames.py:95`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/scripts/render_frames.py#L95)

- Solves: Half-written frames and mixed old and new frames in the film.
- Check: Kill a render mid-frame and rerun.

### Author F to F+N with handles, export F to F+N-1

With t = (frame - F)/N, key every frame from F-2 to F+N+2 so motion blur and interpolation see both sides; use continuous t for rotation and travel and t mod 1 for periodic controls; give wheels and lens rolls a whole number of turns per cycle and tile moving scenery by the exact distance travelled. [`motion.py:11`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/scripts/motion.py#L11)

- Solves: Speed, blur and lighting jump at the wrap.
- Check: Render frame F+N and compare with F.

### Focus distance is depth along the view axis, not eye-to-target length

When keying focus on a point that is off-centre, use dot(point - eye, view_direction). Euclidean length focuses behind the subject, more so at wide angles. [`motion.py:52`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/scripts/motion.py#L52)

- Solves: Soft hero with depth of field on.
- Check: Put the focus point near the frame edge and render at f/2.

### Keyed quaternions need a sign check

When keying camera rotation each frame, negate the new quaternion if its dot with the previous one is negative; keep a free camera with no parent or constraints and handle near-vertical aim (|z| > 0.99999) separately. [`motion.py:50`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/scripts/motion.py#L50)

- Solves: The camera spins the long way between two frames, visible only in motion blur or playback.
- Check: Scrub subframes; print consecutive dot products.

### Studio rig numbers for a glossy object of about 2.7 m across

Three area softboxes aimed at the origin: window 3.3x4.8 at (-3,-2.5,4.7), 490 W, warm (1,0.9,0.74); strip 0.6x4 at (3,1,3), 510 W, cool (0.8,0.92,1); back edge 2.3x0.48 at (-1,3.4,2.1), 355 W, warm (1,0.78,0.5); world (0.36,0.4,0.48); AgX, shutter 0.28, camera f/4, 50 mm. The backdrop is a sweep: floor, quarter circle radius 3, wall. [`studio.py:107`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/scripts/studio.py#L107)

- Solves: A working starting rig with reflections that read on metal.
- Check: Run studio.py and render frames 1, 19, 37, 55.

### Tracking marks: ray test the projected point

Store an object id and a local point; each frame project the evaluated position with world_to_camera_view, drop it if outside 0..1 or clip range, then ray cast from the camera stopping 0.002 units short of the point; a hit means hidden. [`motion.py:85`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/scripts/motion.py#L85)

- Solves: Overlay labels drawn through walls or pinned to screen coordinates.
- Check: Rotate the object: the mark vanishes on the far side.

### Order of passes for a process reveal

Lock camera, shutter, simulation caches and seeds across passes; render matte under neutral fill, then practicals, then roughness, then glass and reflections, then the clean final with lens effects. Wipe edge x = width x (0.57u + 0.43u^2(3-2u)), 5 px core at 1080 wide, 10-12 frames at 24 fps. [`finishing.md:11`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/references/finishing.md#L11)

- Solves: Passes that do not line up break the reveal.
- Check: Silhouettes must match at three poses.

### Frame and sample arithmetic for audio cues

With 1-based frames a cue is at (frame-1)/fps seconds; resample before trimming by sample index (1:25 at 48 kHz = sample 4,080,000); duck music 1-2 dB around hits; verify copied ranges with decoded frame hashes. [`finishing.md:22`](https://github.com/amirmushichge/blender-cinematic-loops/blob/917a4d72e690675896f2bd01255b315871838a45/skills/blender-cinematic-loops/references/finishing.md#L22)

- Solves: Sound drifts from contacts.
- Check: Compare audio and video durations: within one frame or 30 ms.

## What nobody has read

Nothing is left.

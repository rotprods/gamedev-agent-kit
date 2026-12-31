# Adaptive music that changes on the beat without clicks or holes

**Trust.** **Read** = from a source below, not run in an engine. **Measured** = our NumPy signals, not heard
([results](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/adaptive-music/RESULTS.md)). **Simulated** = a clock model. **Idea** = never tried. Loudness targets, encoding loss
and loop import settings are in [game audio](game-audio.md).

## Order of work
1. Write the state table: game state, clip or layer mix, and for each change: from where, to where, fade, stinger.
2. Fix tempo, metre and sample rate. A bar must be a whole number of samples.
3. Render loops and stems of equal length from one project. 4. Build the clock. 5. Add changes. 6. Check by program.

At 128 BPM in 4/4 a bar is 1.875 s: 90 000 samples at 48 kHz.

## 1. Pick the technique

| Technique | Use for | Cost |
|---|---|---|
| Layers (stems in sync, volumes change) | intensity | every stem decodes, even at volume 0 (idea: verify) |
| Clips with a transition table | places, combat on and off | wait for the boundary |
| Stinger on a bus above the music | a hit, a discovery | needs a key that fits, or no pitch |

## 2. Loops that do not click
**Measured**, step across the join over the largest step inside the loop, with the cut half a period late:

| Signal | No fade | 1 ms fade |
|---|---|---|
| 100 Hz sine | 153 | 0.00 |
| 1 kHz sine | 15 | |
| 5 kHz sine | 2.9 | |
| white noise | 0.45 | 0.04 |

- Low steady tones show a bad cut most; noise hides it. For that worst case the ratio is rate / (π × frequency).
- The 1 ms fade reads 0.00 by construction: it starts from the audio that followed the loop end. Render that tail.
- A value check is not enough: a join with matching values and reversed slope passed it. Check the second difference too.
- A short fade is for clicks, not for material out of phase. A linear fade between opposite phases goes **silent** in the
  middle at any length; 200 ms left 91 ms more than 6 dB down. Cut at a matching point instead.
- Keep the tail: render one bar extra and fold the reverb into the start (idea).
- Web Audio loop points have sub-sample accuracy and are interpolated; changes to them apply on the next render block.

## 3. Crossfades
With gains `ga`, `gb` and correlation `r`, power is `ga² + gb² + 2 r ga gb`. **Measured**, middle of the fade:

| Signals | Linear | Equal power (`cos`, `sin`) |
|---|---|---|
| the same (r = 1) | 0 dB | +3 dB |
| half alike (r = 0.5) | -1.4 dB | +1.9 dB |
| unrelated | -3.1 dB | 0 dB |
| inverted | silent | silent |

- Same material, sample-aligned (a filtered or re-orchestrated take): linear. Different music: equal power.
- Sine chords of exactly equal pitch, random phase, gave -0.2 to -13.6 dB. This models the worst case of a new take.
  Neither curve fixes it: change on a bar (idea).
- Godot's interactive stream ramps the **sample amplitude** linearly, so its cross-fade between different pieces dips
  3 dB by the formula (read in the source, not measured in Godot). Tone.js `CrossFade` is equal power.
- Unrelated layers add in power: 2, 4, 8 equal layers give +3, +6, +9 dB RMS.
- Peaks can add more, up to +6, +12, +18 dB if they coincide (arithmetic). Measure the peak of the real mix.

## 4. Change on the bar
- Keep one song clock in **samples or double seconds**, started once. Bar n starts at `start + n * bar`.
- **Simulated:** counting the next bar from the moment the last one really started fell 2.1 s behind after 100 bars.
- A 32-bit float of seconds steps 11.7 samples at 1 hour (computed).
- Never "play when the frame sees the beat". **Simulated** start error:

| 60 fps, block | Asked per frame: mean / max | Scheduled ahead |
|---|---|---|
| 512 samples | 13.7 / 28 ms | 0 by the model |
| 1024 samples | 19.4 / 37 ms | 0 by the model |

- Look ahead further than your longest stall plus one mix block. With 150 ms stalls, 100 ms of look-ahead was late
  71 times in 999, 200 ms never. Longer look-ahead also means a slower answer: cancel or replace what you queued.
- Web: a timer every 25 ms scheduling 0.1 s ahead (cwilso/metronome); Tone.js defaults to `lookAhead` 0.1 s.
- Unity: `AudioSource.PlayScheduled` with `AudioSettings.dspTime`. Its comments advise about 100 to 200 ms ahead;
  its example schedules 1 s ahead and alternates two sources.
- Godot: `AudioStreamInteractive` changes at once, next beat, next bar or end; `AudioStreamSynchronized` runs stems
  together. It needs BPM and bar beats on the stream, or a bar change happens at once. A request exactly on a beat waits
  a whole beat (read).
- Picture synced to music: add the output latency. Godot: `get_playback_position()` + `get_time_since_last_mix()` - `get_output_latency()`.
  Web: `outputLatency`, `getOutputTimestamp()`.

## 5. Memory and streaming
- One second: 16-bit 44 kHz mono WAV 88 KB; 24-bit 96 kHz stereo 576 KB; Ogg Vorbis 128 kb/s 16 KB (Godot's table).
- Stream long music; keep stingers decoded in memory. Unity load types: `DecompressOnLoad`, `CompressedInMemory`,
  `Streaming`. Eight streamed stems are eight decoders: measure on the weakest target (idea).

## 6. Middleware or native
- Native is enough for a transition table and a few synced stems.
- Consider FMOD or Wwise when a composer must author and audition rules without code, with many states or platforms.
  Their documentation and licences were not opened: check price and terms before choosing (idea).
- Either way keep a thin game-side call: `set_state`, `set_intensity`, `stinger` (idea).

## Check by program
- Join: step and second difference against the loop's own. Stems: same length and rate.
- Record the output: lowest short-window RMS across each change; onset of each change against the bar grid.
- Load a 150 ms stall on purpose and count late starts.

## Not done
No engine or device was run, nothing was heard. Unreal (MetaSounds, Quartz) was not read. No ducking or CPU number.

## Sources
Opened 2026-12-31.
- [Godot docs](https://github.com/godotengine/godot-docs) (CC BY 3.0): interactive, synchronized and WAV streams, import, sync.
- [Godot engine](https://github.com/godotengine/godot) (MIT): `audio_stream_interactive.cpp`.
- [Web Audio API](https://github.com/WebAudio/web-audio-api) (W3C).
- [cwilso/metronome](https://github.com/cwilso/metronome) (MIT). [Tone.js](https://github.com/Tonejs/Tone.js) (MIT).
- [UnityCsReference](https://github.com/Unity-Technologies/UnityCsReference) (Unity Reference-Only): audio bindings.
- [miniaudio](https://github.com/mackron/miniaudio) (public domain or MIT-0): scheduled start and stop, loop points.
- [pyloudnorm](https://github.com/csteinmetz1/pyloudnorm) (MIT): the 400 ms gated loudness method.

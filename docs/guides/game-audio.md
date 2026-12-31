# Sound for a game made with agents

Effects, music, voice and loops from code or local models, checked without ears.

**How far to trust it.** We ran a small checker on signals that we made, and a few `ffmpeg` 6.1.1 round trips. We did
not run jsfxr, ACE-Step, Kokoro or nanolize, and we tested no engine. Each rule says which:

| Mark | Meaning |
|---|---|
| **Measured** | we have a number of our own |
| **Read** | we saw it in the source code or docs named. Not tried |
| **Reported** | its author or a second hand source says so. We did not open the page |
| **Idea** | a starting value to tune by ear |

See also the
[game trailer pipeline](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/pipelines/game-trailer-pipeline/README.md)
and, for downloaded sounds, the skill `third-party-game-assets`.

## Decide first

| Need | Use |
|---|---|
| Retro pickups, jumps, hits | jsfxr: a sound is a short list of numbers |
| Whooshes, impacts, beds | your own seeded synth code |
| Real foley | CC0 recordings (idea: synthesis is weak here) |
| Music | ACE-Step 1.5, local |
| Voice | Kokoro, local, rendered ahead of time |

## Order of work

1. **Event table first.** One row per thing that makes a sound. Picture and sound both read it.

   | Field | Example |
   |---|---|
   | `id`, `kind` | `step_grass`, `sfx` |
   | trigger or time | foot down; or `t` in seconds for a film |
   | `strength` 0 to 1, `side` -1 to 1 | 0.6, -0.3 |
   | loop or one-shot, mono or stereo | one-shot, mono |
   | variants, max voices | 6, 4 |

2. Play the game with placeholders (jsfxr, one voice). Fix timing now.
3. Make final sounds, set level, keep WAV masters, import per category.
4. Measure (below). Then a person listens.
5. Write one provenance line per file: file, hash, tool, model revision, prompt or numbers, seed, date, licence.

## Effects from numbers: jsfxr

All **read** in `sfxr.js`.

- **Set `sample_size` to 16.** The default is 8, in the library (line 66), in `sfxr.generate` and in the
  `sfxr-to-wav` command.
- **Use `sample_rate` 44100, 22050, 14700 or 11025.** It renders at 44100, averages `floor(44100 / rate)` samples into one
  and writes your rate in the header (lines 646 and 776). So 32000 plays 5.5 semitones flat and 38 % longer (computed), and
  48000 divides by zero.
- Presets: `pickupCoin`, `laserShoot`, `explosion`, `powerUp`, `hitHurt`, `jump`, `blipSelect`, `synth`, `tone`,
  `click`, `random`. `mutate` moves some values a little.
- Presets and noise use `Math.random` with no seed. Save the JSON **and** the rendered WAV.
- **The short share string drops volume, rate and bit depth.** The library loads it at `sound_vol` 0.5 and `sfxr-to-wav` at
  0.25, about 7 dB apart, both 8 bit. Keep the JSON.
- For takes, do not use `mutate` (no limits, can write a NaN): jitter pitch and decay yourself, seeded.
- Length is **at most** `(a² + s² + d²) * 100000 / 44100` seconds (`p_env_attack`, `p_env_sustain`, `p_env_decay`). A
  `p_freq_limit` above 0 can end it sooner. Pitch: `Hz = 3528 * (p_base_freq² + 0.001)`.
- The renderer counts clipped samples in `clipping`. Require 0. Peak of a sine is about
  `2 * (exp(sound_vol) - 1) * (1 + 2 * p_env_punch)` (computed), half for a square wave.

In your own synth code: seed every random source, guard buffer writes, assert finite, not silent and exact length,
then scale to about 0.88 of full scale (**read**: nanolize `references/audio.md`).

## Never the same step twice

- Make 4 to 8 takes per step and hit (idea).
- Pick at random but never the last one. Godot has this: `AudioStreamRandomizer`, mode
  `PLAYBACK_RANDOM_NO_REPEATS`, with `random_pitch` and `random_volume_offset_db` (**read**, class reference).
  `random_pitch` is a frequency multiplier: 1.0 is no change.
- Start with pitch ±5 % and level ±2 dB (idea).

## Limits of voices

- In Godot, `max_polyphony` is **1** by default, and a new play cuts the oldest (**read**). Raise it for impacts.
- Give each category a cap and a rule for who loses. Start (idea): steps 4, impacts 8, voice lines 1, music 1.
- Test the busiest moment. Limits of other engines were not read.

With many sources in your own mixer, use virtual voices (**read**:
[Earth Online](https://github.com/duolahypercho/earthonline)):

- Every 4 steps, score each source as `level * 4^priority`, with its own priority number. Multiply the score of a playing
  voice by 1.5, so voices do not swap back and forth. Mix the best 64 of up to 384.
- The others stay **virtual**: their playhead moves on. Fade changes over 12 ms. The audio thread never allocates or locks.
- Start and stop at two distances (110 m in, 130 m out for its traffic).
- One loop on two sources in step sounds hollow. Offset each by its id and vary pitch by ±8 %.
- **Check:** among 150 loud priority 1 sources, one quiet priority 7 source is heard.

Engine and crash sound are in [vehicles and traffic](vehicles-and-traffic.md).

## Music: ACE-Step 1.5

All **read** in the code unless marked.

- **Beds: pass `lyrics="[Instrumental]"`.** `generate_music` never reads the `instrumental` field.
- `bpm` (30 to 300), `keyscale` and `timesignature` are fields; style and instruments go in the caption; sections go in the
  lyrics as tags. `duration` 10 to 600 s.
- **Keep the caption short.** The prompt is cut at 256 tokens, and tempo and key come last.
- Repeatable runs: `use_random_seed` false and **one seed per item**: the default batch is 2 and one seed fixes only the
  first. A `reference_audio` file is sliced at random, outside the seed.
- Turbo models use 8 `inference_steps`. Set `shift` 3.0 yourself (the docs recommend it; the default is 1.0).
- Ask for `wav32` or `flac` (48 kHz). `enable_normalization` is on and sets the **peak** of the whole file to -1 dBFS. Its docstring says
  loudness. It is not. For patches and stems turn it off, or the kept audio changes level. Set loudness after.
- Variants: keep `seed`, change `retake_seed`, raise `retake_variance` from 0 (the same take) to 1.
- **BPM is a hint:** its authors say 120 may come out as 118 or 122. Measure the beats before you cut a loop.

**Repaint** (redo or extend a part):

- `repaint_wav_crossfade_sec` and `repaint_latent_crossfade_frames` are accepted and **ignored**. `repaint_mode` and
  `repaint_strength` (`s`) decide. Balanced mode fades the waveform over `0.05 * (1 - s)` s: 25 ms at the default 0.5, a
  hard cut at 1.0. Conservative mode fades 50 ms.
- `s` 0 keeps most and 1.0 keeps nothing. The comment in the code says the reverse.
- In a script set `chunk_mask_mode` to `explicit` (the default `auto` does not mark the interval), and set `instruction`
  from `constants.TASK_INSTRUCTIONS`: it stays the text-to-music one. Region edges land on 40 ms steps.
- To extend, start the region below 0 or end it past the file. Stems and added layers need a base model, not turbo.

**Before you install or start it**

| What happens | Where (read) | Do |
|---|---|---|
| macOS scripts run `git fetch` at launch | `CHECK_UPDATE` | set `false` |
| If `uv` is missing they ask, then pipe a download into a shell | `install_uv.sh:58` | install `uv` first |
| Portable build may `pip install` MLX unasked | `start_gradio_ui_macos.sh:269` | treat as unpinned |
| Models load with `trust_remote_code=True` | `llm_inference.py:404` | pin revision, read its `.py` |
| No API key, no authentication | `api/http/auth.py:67` | keep `127.0.0.1` or set `ACESTEP_API_KEY` |
| Bundled agent skills can send data to outside APIs | `.claude/skills/` | decide before opening the clone in an agent |

On a Mac the memory budget is `torch.mps.recommended_max_memory()`, less than the RAM (`gpu_config.py:595`).
The download is about 10 GB (reported).

**Rights.** Code: MIT (`LICENSE`). Weights and training data: the model cards are reported to say MIT, and licensed,
royalty-free or synthetic data. We could not open them. The README asks you to check originality and disclose AI use.

## Voice: Kokoro

- **Spanish exists.** `lang_code='e'` (also `es`), with voices `ef_dora`, `em_alex`, `em_santa` (**read**:
  `pipeline.py`, `kokoro.js/voices/`). The voice list in `kokoro.js/src/voices.js` grades all three **D**, with
  target quality C. Audition them before you plan a Spanish game around them. The accent was not checked.
- **JavaScript is English only.** `kokoro.js` comments out the other voices and its phonemiser knows `a` and `b`.
- Spanish text goes through eSpeak NG and is split only at sentence ends, into chunks of up to about 400 characters. A
  longer sentence stays whole. Over 510 phonemes it is cut off, **silently**: the package disables its own log messages at
  import (**read**). Call `logger.enable("kokoro")` and keep lines short, about 300 characters at most (idea).
- **Dry run the whole script:** `KPipeline(lang_code='e', model=False)` gives phonemes and no audio. Check the length and
  names, and check that every symbol is in `model.vocab`: unknown ones are dropped without a word.
- Fix a name by editing its phoneme string and passing it to `generate_from_tokens`.
- `"ef_dora,em_alex"` averages two voices. Audition short barks too: the style depends on line length (inferred).
- Lip sync: `result.pred_dur` counts frames of 25 ms per phoneme, plus start and end markers.
- eSpeak `es` is Spain; `es-419` in `pipeline.g2p` may give Latin American phonemes (idea).
- Output is 24 kHz mono. Resample on export.
- English may download a spaCy model at first run (**read**: `misaki/en.py:527`). Do the first run on purpose.
- Mac GPU: `PYTORCH_ENABLE_MPS_FALLBACK=1` (reported by its README).
- Check every line: transcribe it with local speech-to-text and compare with the script. Watch names and numbers.

**Rights.** Code: Apache-2.0 (`LICENSE`). Weights: the README calls them Apache-licensed; the model card was not
opened. The Python front end uses `phonemizer-fork` and eSpeak NG, reported as GPL-3: ship the rendered WAV files,
not the pipeline. `kokoro.js` depends on `phonemizer`, listed as Apache-2.0 in its lock file, and it calls an
eSpeak NG build: settle that before you ship it inside a game. Never imitate a real person. Recording an actor
needs written consent that names the game and the use.

## Loops that close

1. Choose tempo so the loop is a whole number of samples (generated music: the measured one):
   `N = bars * beats * 60 * rate / bpm`.
   At 120 BPM, 4/4, 8 bars, 48 kHz: `N = 768000`.
2. In your own synth, run filters round the buffer twice and use whole tone cycles. Else render `N` plus a tail,
   cross-fade the tail into the head, equal power, 50 to 200 ms (idea), and cut to `N`.
3. Master in WAV. Test what you ship, after decoding it.
4. Loop with the engine's loop flag, never by playing again when a sound ends.

**What encoding did to a 48000-sample loop** (**measured**: `ffmpeg` 6.1.1, default settings, three steady tones,
encoded and decoded by `ffmpeg`):

| Format | Decoded length | Join |
|---|---|---|
| FLAC | 48000 | clean |
| Opus | 48000 | clean |
| MP3 | 48000 | flagged, slightly |
| AAC (`.m4a`) | 48128 | length wrong |
| Ogg Vorbis | 47872 | length wrong, click |

An engine's decoder may differ. Trust no format by name. Record the engine output for three loops and test it.

| Engine | Do (read) | Avoid |
|---|---|---|
| Godot | WAV: loop mode Forward, loop points in samples. Ogg: `loop` and `loop_offset` in seconds | **Trim** (cuts below -50 dB, adds 500-sample fades) and **Normalize** on loop files |
| Web Audio | `loop` on an `AudioBufferSourceNode`, `loopStart` and `loopEnd` in seconds | starting audio before the page is allowed to |
| Unreal | the Looping flag of the Wave Player node (reported) | the Sound Cue Looping node (reported: not seamless) |
| Unity | WAV source; test each platform's compression (reported) | MP3 for loops |

## Loudness and formats

| Delivery | Integrated | True peak | Source |
|---|---|---|---|
| Home console or PC game | -24 LUFS ±2 | -1 dBTP | Sony ASWG-R001 (reported) |
| Portable | -18 LUFS ±2 | -1 dBTP | the same (reported) |
| Phone and web game | -18 to -16 LUFS | -1 dBTP | idea |
| Online trailer | about -14 LUFS | -1 dBTP | idea |

- Game targets are for the **whole mix over a long stretch of play** (30 minutes, reported), not for each file.
- Per file (idea): music beds at one value, voice at another, then balance on buses. Lower music 6 to 9 dB under voice.
- Sounds under 400 ms have no integrated loudness. Match them by peak and ear.
- `loudnorm` in `ffmpeg` runs in two passes. Defaults are I -24, TP -2, LRA 7. It stays linear only if the gain keeps
  the true peak under `TP` and the input range is within `LRA`; otherwise it goes dynamic and can resample to 192 kHz
  (**read**: `af_loudnorm.c`). Always add `-ar 48000` and read `normalization_type` in the output.

| Category | Ship as | Channels |
|---|---|---|
| Short effects, UI | WAV (PCM or ADPCM) | mono if placed in 3D |
| Music, long ambience | streamed Vorbis or Opus, loop tested | stereo |
| Voice | Vorbis or Opus | mono |

## What a program can measure, and what it cannot

| A program can check | A person must judge |
|---|---|
| silence, clipping, peak, true peak, loudness | whether it sounds good |
| exact length, silence at the start | whether it fits the action and the place |
| a sharp click at a loop join | a jump in harmony, rhythm or reverb at the join |
| one onset near each event (6 dB rise, 20 ms window, **read**: nanolize `soundcheck.py`) | the mix in the game, on a phone speaker and on headphones |
| two synth runs give equal bytes | whether repetition tires, whether a voice acts |

Also without ears (not run): equal hashes for one request twice; after a repaint with normalization off, no change outside the
region and its fade.

A click test misses cuts. In our sweep **without** the expected length, it caught 100 of 100 random
cuts of steady tones, but 20 of 100 cuts of a drum loop and 35 of 100 of a noise bed (**measured**). Noise hides a
cut from the waveform. **Always pass the expected length**: a bad cut almost always changes it.

The program `check_wav.py`, of the skill
[game-audio-check](https://github.com/rotprods/gamedev-agent-kit/blob/main/.claude/skills/game-audio-check/SKILL.md), does the first three rows on the left. Its loudness was within 0.05 LU of `ffmpeg ebur128` on
three synthetic files (**measured**).

```bash
python3 .claude/skills/game-audio-check/scripts/check_wav.py --loop --frames 768000 music.wav
python3 .claude/skills/game-audio-check/scripts/check_wav.py --max-lead-ms 10 hit_01.wav hit_02.wav
```

## Video composed by code

The **read** rules come from the `nano-code2video` skill of nanolize (Apache-2.0).

- Constants first: width, height, fps, duration. `frames = round(duration * fps)`, `samples = round(duration * 48000)`.
- One shot table drives picture, captions and audio cues. Seeded randomness, no clock time.
- **A clip that closes:** `t = frame / frames`, never render frame number `frames`, and make every motion complete
  whole turns. See
  [send time around a circle](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/animation/send-time-around-a-circle.md).
- Contact sheet: 6 to 8 key frames in one image, look once or twice, then render all (**read**).
- Numbers: size, fps, frame count, audio length within one frame of picture, sound not silent. No `-shortest`: it
  hides a length error.
- Wrap check: the difference from the last frame to the first must be like the difference between two neighbours.
  On a test pattern built to close we got 30.7 dB PSNR across the wrap and 30.2 dB inside (**measured**).
- Master: H.264, `yuv420p`, bt709 tags, AAC, `+faststart` (**read**: `filmwork/master.py`).

```bash
ffmpeg -i v.mp4 -vf "select='not(mod(n\,6))',scale=320:-1,tile=4x2" -frames:v 1 sheet.jpg
```

Change the 6 so that eight frames cover the clip.

**Do not install nanolize for this.** Its runner passes `--dangerously-skip-permissions` to the agents it starts
(`runners/_claude_session.py:727`). Their only fence is bubblewrap, which is Linux only. With `"sandbox": "none"`
they run with no fence (lines 281, 557): **on a Mac, never set that**. Its capture script starts Chromium with
`--no-sandbox` (`capture.cjs:28`): render only your own pages.

## When it sounds wrong

| You hear | Cause | Fix |
|---|---|---|
| Crunchy effects | 8 bit default | `sample_size: 16` |
| Machine-gun steps | one take | takes, no repeats |
| Impacts cut off | voice limit of 1 | raise `max_polyphony` |
| Buried effects | music peak normalized | set loudness and bus levels |
| Loop clicks | codec length, import trim | check length, Trim off |
| Line ends early, no message | over 510 phonemes | short lines, dry run |

## Not done

Only `ffmpeg` and our checker were run. No speed, memory, quality or engine loop was measured. Weight licences and
the Sony loudness document were not opened. Nothing here is legal advice.

## Sources

Read on 2026-12-30 and 2026-12-31.

| Source | Commit | Licence |
|---|---|---|
| [chr15m/jsfxr](https://github.com/chr15m/jsfxr) | `b7b6aa27` | Unlicense (`UNLICENSE`) |
| [ACE-Music/ACE-Step-1.5](https://github.com/ACE-Music/ACE-Step-1.5) | `2e59c9d0` | MIT (`LICENSE`), code |
| [hexgrad/kokoro](https://github.com/hexgrad/kokoro) | `dfb907a0` | Apache-2.0 (`LICENSE`), code |
| [hexgrad/misaki](https://github.com/hexgrad/misaki) | `fba12365` | Apache-2.0 (`LICENSE`) |
| Earth Online, linked above | `cef5689f` | Apache-2.0 for its own code; only the ideas |
| [NVlabs/nanolize](https://github.com/NVlabs/nanolize) | `7971439b` | Apache-2.0; harness lists third-party files with their own terms |
| [godot-docs](https://github.com/godotengine/godot-docs), [godot](https://github.com/godotengine/godot) | `c8f23328`, `b729a56c` | not checked |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg), [Web Audio spec](https://github.com/WebAudio/web-audio-api) | `cf5d3bd7`, `f0d739d8` | not checked |

[Sources, one by one](../sources/README.md).

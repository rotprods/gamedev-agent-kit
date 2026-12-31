# ACE-Music/ACE-Step-1.5

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Local music with seed, repaint and variants; the script API has silent traps.

| | |
|---|---|
| Repository | [ACE-Music/ACE-Step-1.5](https://github.com/ACE-Music/ACE-Step-1.5), commit `2e59c9d00d` |
| Licence | MIT (code, LICENSE); weights not checked |
| Verdict | **adopt**: use it |
| Read | 3 %: 304 of 11246 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["GenerationParams"]
  n1["generate_music"]
  n2["5 Hz LM"]
  n3["prompt builder"]
  n4["source audio"]
  n5["chunk mask"]
  n6["DiT sampler"]
  n7["VAE tiled decode"]
  n8["waveform splice"]
  n9["normalize and fade"]
  n10["AudioSaver"]
  n0 -->|configures| n1
  n1 -->|calls| n2
  n2 -->|feeds| n3
  n1 -->|calls| n3
  n4 -->|feeds| n5
  n3 -->|feeds| n6
  n5 -->|feeds| n6
  n6 -->|feeds| n7
  n7 -->|feeds| n8
  n4 -->|feeds| n8
  n8 -->|feeds| n9
  n9 -->|feeds| n10
```

- **GenerationParams**: request fields (`acestep/inference.py`)
- **generate_music**: LM phase, DiT phase, post (`acestep/inference.py`)
- **5 Hz LM**: plans metadata and audio codes (`acestep/llm_inference.py`)
- **prompt builder**: instruction, caption, metas, lyrics; 256 tokens (`acestep/core/generation/handler/conditioning_text.py`)
- **source audio**: 48 kHz stereo, padding for outpaint (`acestep/core/generation/handler/padding_utils.py`)
- **chunk mask**: repaint interval at 25 Hz (`acestep/core/generation/handler/conditioning_masks.py`)
- **DiT sampler**: 8 turbo steps, retake, cover, injection (`acestep/models/turbo/modeling_acestep_v15_turbo.py`)
- **VAE tiled decode**: latents to 48 kHz (`acestep/core/generation/handler/vae_decode_chunks.py`)
- **waveform splice**: restores untouched audio (`acestep/core/generation/handler/repaint_waveform_splice.py`)
- **normalize and fade**: peak -1 dBFS (`acestep/audio_utils.py`)
- **AudioSaver**: flac, wav32, mp3, opus, aac (`acestep/audio_utils.py`)

## What we took from it

### Repaint crossfade settings are overwritten

In the Python API, repaint_wav_crossfade_sec and repaint_latent_crossfade_frames are accepted and then unused. repaint_mode and repaint_strength (s) decide. Balanced: share of steps that keep the source = 1-s, latent fade = round(25*(1-s)) frames at 25 Hz, waveform fade = 0.05*(1-s) s. At the default s=0.5 that is 4 of 8 steps, 12 frames and 25 ms. Conservative is 1.0, 25 frames, 50 ms. Balanced with s=1.0 is a hard cut. [`generate_music.py:421`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/generate_music.py#L421)

- Solves: The kit says a repaint is a hard cut by default. It is not, and setting the named field changes nothing.
- Check: Repaint twice with the same seed and repaint_wav_crossfade_sec 0 and 0.5: the files are equal. Then change repaint_strength: they differ.

### instrumental=True does nothing in generate_music

GenerationParams has an instrumental field and its docstring says it overrides lyrics. generate_music never reads it (searched inference.py and the generation handler). The API server derives the flag from the lyrics. Pass lyrics="[Instrumental]" or section tags. [`inference.py:63`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/inference.py#L63)

- Solves: A game music bed may come out with singing, or the result depends on the LM.
- Check: Grep inference.py for params.instrumental: no hit. Set lyrics to [Instrumental] in every bed request and listen.

### Python API keeps the text2music instruction for other tasks

instruction defaults to the text2music sentence and is passed through unchanged for repaint, lego, extract and complete. Only audio codes switch it (to cover). Set it from constants.TASK_INSTRUCTIONS, for example "Generate the DRUMS track based on the audio context:" (lego) or "Extract the VOCALS track from the audio:". The docstring's claim that it is generated when empty is not what the handler does. [`generate_music_request.py:56`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/generate_music_request.py#L56)

- Solves: Lego and extract need the track name, or the model is not told what to make.
- Check: Log the DiT text prompt (the handler prints it at info level) and read its Instruction block.

### Extend or prepend by painting outside the file

For repaint, a negative repainting_start pads silence on the left and an end past the file pads it on the right; the padded part is then generated from the context. Chain calls to grow a track: keep the tail as context and ask for more. The author gives 3 to 90 s per operation. [`padding_utils.py:48`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/padding_utils.py#L48)

- Solves: Long music beds, intros and endings from one good take, without a second song glued on.
- Check: Output length equals source plus padding; the old part matches the source away from the fade.

### Variants of a good take with retake_variance

noise = cos(v*pi/2)*n_seed + sin(v*pi/2)*n_retake. v=0 is the same take, v=1 is the retake seed, small v is a near variation, and the noise keeps unit variance. Keep seed fixed and change retake_seed. [`modeling_acestep_v15_turbo.py:2045`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/models/turbo/modeling_acestep_v15_turbo.py#L2045)

- Solves: Several matched intensity or anti-repetition variants of one theme. The same formula works for any diffusion sampler.
- Check: v=0 reproduces the file; rising v drifts further.

### A long caption can cut off bpm, key and duration

The text prompt is Instruction, then Caption, then Metas, and it is truncated at 256 tokens. The metadata is at the end, so a long caption (your own or the LM's rewrite) pushes it out. The stated 512 character limit does not protect you. [`conditioning_text.py:131`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/conditioning_text.py#L131)

- Solves: Tempo and key are silently ignored.
- Check: The handler logs the prompt: count its tokens. Keep captions near two or three sentences; set use_cot_caption False when exact.

### BPM is a hint: measure before cutting a loop

The authors say a request for 120 may come out as 118 or 122. Loop length computed from the requested tempo then drifts off the bar. Measure beats in the output and cut on the measured bar, or time-stretch. Common range 60 to 180 and 4/4 are the most reliable; 30 to 60 s and 2 to 4 min lengths are the stable ones. [`Tutorial.md:684`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/docs/en/Tutorial.md#L684)

- Solves: A loop cut at the nominal sample count stumbles at the join.
- Check: Onset-track the render and compare the measured period with 60/bpm.

### repaint_strength comment is backwards

The dataclass comment says 0.0 is aggressive and 1.0 conservative. The code does the opposite: injection ratio = 1 - strength, so 1.0 is pure diffusion and 0.0 keeps most. [`inference.py:178`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/inference.py#L178)

- Solves: An agent that follows the comment moves the value the wrong way.
- Check: Render s=0 and s=1 with one seed and compare the repainted region with the source.

### Set chunk_mask_mode explicit for repaint

The default chunk_mask_mode is auto, which overwrites the chunk mask with 2.0 so the model is not told the interval as a mask. Gradio selects explicit for repaint; a script must do it. The mask runs on latent frames of 1920 samples, so region edges land on 40 ms steps. [`conditioning_masks.py:77`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/conditioning_masks.py#L77)

- Solves: Script repaints behave differently from the UI.
- Check: Compare auto and explicit with one seed; place edges on multiples of 0.04 s.

### Waveform splice keeps the untouched audio

After decoding, samples outside the repaint interval are replaced by the source waveform, with a linear ramp that sits outside the interval. So the VAE round trip does not degrade the kept part. Mode aggressive skips the splice, and then the whole file is the VAE's version. [`repaint_waveform_splice.py:108`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/repaint_waveform_splice.py#L108)

- Solves: Repeated edits do not wear down the rest of the track. Copy this for any generative patch of audio.
- Check: Subtract source from output outside the region plus fade: zero when normalization is off.

### Peak normalization also moves the kept audio

Normalization runs after the splice, on the whole file, to -1 dBFS peak. A louder new region turns the old part down. For patches and stems set enable_normalization=False and set loudness yourself once. Source audio is also resampled to 48 kHz stereo and clamped to [-1,1]. [`inference.py:1004`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/inference.py#L1004)

- Solves: A patched bed or a set of stems no longer matches in level.
- Check: Compare RMS of an untouched second before and after.

### audio_cover_strength is a share of the steps

The source codes condition only the first int(steps*strength) denoising steps; after that the sampler switches to text only. With 8 turbo steps the values move in 1/8 jumps, and 0.2 means one step. cover_noise_strength instead starts from a noised copy of the source at the schedule point nearest 1-strength and skips the earlier steps. [`modeling_acestep_v15_turbo.py:2091`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/models/turbo/modeling_acestep_v15_turbo.py#L2091)

- Solves: Explains what the two cover knobs do, so restyling a theme (same tune, new mood) is predictable.
- Check: 0.5 and 0.6 give equal results with 8 steps (both int = 4).

### Turbo needs shift=3.0 by hand

Turbo ignores guidance_scale (forced to 1.0) but the default shift 1.0 is used as given. The docs recommend 3.0: t' = 3t/(1+2t), which gives for 8 steps 1, .955, .90, .833, .75, .643, .50, .30. With a step count given, any shift is applied continuously; rounding to 1, 2, 3 happens only without one. [`INFERENCE.md:362`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/docs/en/INFERENCE.md#L362)

- Solves: The default settings are not the recommended ones.
- Check: A/B shift 1 and 3 with one seed.

### A fixed seed fixes only the first item of a batch

The default batch_size is 2. With one seed and use_random_seed False, item 1 uses it and the others get random seeds. use_random_seed True ignores the seed altogether. Pass one seed per item. [`task_utils.py:51`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/task_utils.py#L51)

- Solves: Variants cannot be rebuilt.
- Check: Run the same call twice and hash every file.

### Reference audio is sampled at random, outside the seed

A reference file is repeated to at least 30 s, then three 10 s slices are cut at random starts from its front, middle and back thirds, using Python random. The DiT seed does not fix them. It steers timbre and mix, not melody. [`io_audio.py:158`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/io_audio.py#L158)

- Solves: Runs with a style reference do not repeat.
- Check: Same seed, two runs with reference_audio: compare hashes. Cut your own 30 s file so each third is exactly 10 s to remove the choice.

### Tempo, key and meter go in fields, not in the caption

The caption holds style, mood, instruments, timbre and production words. bpm, keyscale and timesignature go in their fields. Lyrics hold the time line as section tags with at most one modifier, such as [Chorus - anthemic]; instruments named there must agree with the caption. Stacked tags may be sung as words. [`Tutorial.md:700`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/docs/en/Tutorial.md#L700)

- Solves: Conflicting or stacked prompts lower quality.
- Check: Keep the prompt as data with these fields and lint it: no digits followed by BPM in the caption, one dash per tag.

### Decode long audio in windows with context, keep only the core

The VAE decodes chunks whose stride is chunk - 2*overlap; each window gets overlap latent frames of context on both sides (default 64, about 2.6 s), and the context samples (frames times upsample factor) are trimmed off before concatenating. No cross-fade is needed; overlap never goes below 4. [`vae_decode_chunks.py:106`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/vae_decode_chunks.py#L106)

- Solves: Chunked generation or rendering without clicks or memory spikes.
- Check: Compare chunked and whole decode sample by sample near each boundary.

### Stems and layers need the base model

extract, lego and complete exist only on base models (turbo has text2music, repaint and cover). Track names: woodwinds, brass, fx, synth, strings, percussion, keyboard, guitar, bass, drums, backing_vocals, vocals. The LM is skipped for them, so the caption you give is what is used. [`constants.py:82`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/constants.py#L82)

- Solves: Plan the model download before promising adaptive music layers.
- Check: Check the model variant before the call; sum of lego layers against the backing for level and timing.

### Requested duration is rounded to 0.1 s

The silent target used for text2music is round(duration,1) seconds at 48 kHz, and latents are 1920 samples (25 Hz). Ask for more than the loop needs and cut to the exact sample yourself. [`task_utils.py:120`](https://github.com/ACE-Music/ACE-Step-1.5/blob/2e59c9d00d62c86ddb3d3b779203a20663f001f7/acestep/core/generation/handler/task_utils.py#L120)

- Solves: A 21.333 s loop cannot be requested exactly.
- Check: Read the frame count of the output.

## What nobody has read

- training, LoRA, UI, API server, MLX, llm_inference.py, most of the DiT model code: outside the packet
- docs/en API, install, GPU, benchmark, Gradio pages; rest of INFERENCE.md; parts of the musicians guide: not about sound control
- core/scoring beyond the header; flow edit; .claude skills other than songwriting and the first part of acestep: lyrics scoring and API wrappers
- anything about seamless loops: a search of docs, examples and generation code found none

# hexgrad/kokoro

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Small local voice with Spanish through eSpeak; needs your own checks.

| | |
|---|---|
| Repository | [hexgrad/kokoro](https://github.com/hexgrad/kokoro), commit `dfb907a02b` |
| Licence | Apache-2.0 (LICENSE), code; weights not checked |
| Verdict | **adopt**: use it |
| Read | 20 %: 77 of 379 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["script text"]
  n1["misaki English"]
  n2["eSpeak G2P"]
  n3["chunker"]
  n4["voice packs"]
  n5["vocab filter"]
  n6["duration predictor"]
  n7["iSTFT decoder"]
  n8["CLI writer"]
  n9["kokoro.js"]
  n0 -->|feeds| n1
  n0 -->|feeds| n2
  n1 -->|feeds| n3
  n2 -->|feeds| n3
  n3 -->|feeds| n5
  n4 -->|configures| n6
  n5 -->|feeds| n6
  n6 -->|feeds| n7
  n4 -->|configures| n7
  n7 -->|streams| n8
```

- **script text**: split on newlines (`kokoro/pipeline.py`)
- **misaki English**: words to phonemes, timestamps (`kokoro/pipeline.py`)
- **eSpeak G2P**: Spanish and others (`kokoro/pipeline.py`)
- **chunker**: 510 phoneme limit (`kokoro/pipeline.py`)
- **voice packs**: style by length, averaging (`kokoro/pipeline.py`)
- **vocab filter**: drops unknown (`kokoro/model.py`)
- **duration predictor**: pred_dur, speed (`kokoro/model.py`)
- **iSTFT decoder**: 24 kHz audio (`kokoro/istftnet.py`)
- **CLI writer**: int16 wav (`kokoro/__main__.py`)
- **kokoro.js**: English only, sentence stream (`kokoro.js/src/kokoro.js`)

## What we took from it

### Truncation warnings are switched off

The package calls logger.disable("kokoro") at import, which mutes its loguru messages, including the truncation at 510 phonemes, the language mismatch of a voice and the non-English chunking warning. Call logger.enable("kokoro") or check len(ps) yourself. [`__init__.py:20`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/__init__.py#L20)

- Solves: The kit says a long line is cut with a warning. By default it is cut silently.
- Check: Feed an over-long Spanish sentence with no full stop: no message, short audio.

### Unknown phonemes are dropped without a word

The model maps each phoneme character through its vocabulary and removes the ones it lacks. A typo in a hand-written phoneme string, or a symbol from another phonemizer, just vanishes. [`model.py:128`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/model.py#L128)

- Solves: Missing sounds in names, with no error.
- Check: assert not [c for c in ps if c not in model.vocab] for every line.

### Dry run: phonemes of the whole script, no audio

KPipeline(lang_code='e', model=False) yields text and phonemes only. Run the full dialogue through it: check length under 510, look at names, numbers and abbreviations, and diff the phoneme file in review before rendering. [`pipeline.py:59`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/pipeline.py#L59)

- Solves: Catches pronunciation errors in text form, which an agent can read and ears are not needed for.
- Check: The dump is stable between runs.

### Force a pronunciation with raw phonemes

generate_from_tokens accepts a phoneme string (at most 510, else an error) in place of text. So: phonemize, fix the wrong word in the string, synthesize. This also works for Spanish. The [word]\(/phonemes/) markup shown in the README is demonstrated only for the English front end. [`pipeline.py:272`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/pipeline.py#L272)

- Solves: Invented names and game terms in Spanish can be fixed by hand.
- Check: Transcribe the result with speech-to-text.

### Lip sync for Spanish from pred_dur

Spanish results carry no word tokens, but result.pred_dur has one duration per input id (start and end markers included), in frames of 25 ms (600 samples at 24 kHz). Walk the phoneme string against it and map each phoneme to a mouth shape. Remove characters not in the vocabulary first, or the index slides. [`pipeline.py:297`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/pipeline.py#L297)

- Solves: Mouth animation for characters in any language without a forced aligner. (Derived from the code, not run.)
- Check: sum(pred_dur)*600 should equal the sample count.

### Blend voices by name

A comma separated voice string such as "ef_dora,em_alex" loads each style pack and averages them. It also accepts a tensor, so a weighted mix is possible. [`pipeline.py:176`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/pipeline.py#L176)

- Solves: More character voices than the three Spanish ones. Audition them; quality of blends is untested.
- Check: Render one line with each parent and the blend.

### Voice style depends on line length

The style vector is picked by phoneme count: pack[len(ps)-1]. A two-phoneme bark and a long sentence use different rows of the voice file, so very short lines can sound unlike the rest. speed may be a function of len(ps) to compensate. [`pipeline.py:242`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/pipeline.py#L242)

- Solves: Barks and one-word lines may not match the character. (The effect on sound is inferred.)
- Check: Render barks alone and inside a carrier sentence and compare; if better, render in a carrier and cut on pred_dur.

### Spanish is chunked only between sentences

For non-English text the pipeline splits at . ! ? and packs sentences up to 400 characters. A single sentence longer than that stays whole and is cut at 510 phonemes. Split lines on newlines and commas yourself. The command line tool writes chunks back to back with no pause. [`pipeline.py:402`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/pipeline.py#L402)

- Solves: Long lines lose their end.
- Check: Max characters per line in the script linter, about 300 (idea).

### eSpeak code 'es' picks the accent

lang_code 'e' builds EspeakG2P(language='es'). To try Latin American phonemes, replace pipeline.g2p with espeak.EspeakG2P(language='es-419'). In eSpeak NG 'es' is the Spain variety; that and the swap were not run here, and the voices keep their own timbre. [`pipeline.py:29`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/pipeline.py#L29)

- Solves: A project must choose Spain or Latin America and keep it in all lines.
- Check: Dry run a sentence with c and z and compare the phonemes (θ or s).

### The CLI converts to 16 bit without a clip guard

Audio is multiplied by 32767 and cast to int16. A sample outside [-1,1] would wrap into a loud click. Clamp in your own writer and add silence between lines there. [`__main__.py:64`](https://github.com/hexgrad/kokoro/blob/dfb907a02bba8152ca444717ca5d78747ccb4bec/kokoro/__main__.py#L64)

- Solves: Rare clicks in batch renders (the model's range was not checked).
- Check: Count samples with magnitude over 1 before casting.

## What nobody has read

- modules.py, custom_stft.py, most of istftnet.py, demo UI, tests: network internals
- Spanish phonemizer itself (misaki.espeak) and the model vocabulary: not in this repository

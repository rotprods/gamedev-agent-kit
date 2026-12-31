# chr15m/jsfxr

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Tiny, public domain, fully readable synth.

| | |
|---|---|
| Repository | [chr15m/jsfxr](https://github.com/chr15m/jsfxr), commit `b7b6aa27d6` |
| Licence | Unlicense (UNLICENSE) |
| Verdict | **adopt**: use it |
| Read | 67 %: 49 of 73 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["presets"]
  n1["Params"]
  n2["base58 codec"]
  n3["SoundEffect.init"]
  n4["getRawBuffer"]
  n5["riffwave"]
  n6["sfxr-to-wav"]
  n7["Web Audio playback"]
  n0 -->|configures| n1
  n2 -->|feeds| n1
  n1 -->|feeds| n3
  n3 -->|feeds| n4
  n4 -->|feeds| n5
  n4 -->|feeds| n7
  n6 -->|calls| n1
  n6 -->|calls| n5
```

- **presets**: random parameters (`sfxr.js`)
- **Params**: 22 numbers plus output settings (`sfxr.js`)
- **base58 codec**: share string (`sfxr.js`)
- **SoundEffect.init**: sliders to per-sample values (`sfxr.js`)
- **getRawBuffer**: oscillator, filters, flanger, envelope (`sfxr.js`)
- **riffwave**: WAV data URI (`riffwave.js`)
- **sfxr-to-wav**: file from string or JSON (`sfxr-to-wav`)
- **Web Audio playback**: plays float samples (`sfxr.js`)

## What we took from it

### Some sample rates play at the wrong pitch

The renderer always computes at 44100 and averages floor(44100/sample_rate) samples into one, but writes your rate in the header. Only integer divisors are right (44100, 22050, 14700, 11025). 32000 keeps every sample and plays 5.5 semitones flat and 38% longer; 8000 gives about 1.7 semitones flat. 48000 divides by zero. [`sfxr.js:646`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L646)

- Solves: The kit says any rate of 44100 or lower is safe. It is not.
- Check: Render the tone preset (440 Hz) at each rate and measure the frequency.

### The share string drops volume, rate and bit depth

The base58 string holds only wave_type and 22 p_ values. Loaded through the library it gets sound_vol 0.5, 8 bit; loaded through sfxr-to-wav it gets sound_vol 0.25, 8 bit. The same sound is about 7 dB louder in one than the other, and can clip. Store the JSON with sound_vol, sample_rate and sample_size, and pipe JSON into the CLI. [`sfxr.js:136`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L136)

- Solves: A saved sound does not come back the same.
- Check: Encode, decode and compare the three fields; compare peaks of the two paths.

### Gain formula and why presets clip

gain = exp(sound_vol)-1 (0.25 gives 0.284, 0.5 gives 0.649). With no flanger offset the flanger still adds the sample to itself, so level doubles. Sustain is 1+2*punch at its start. A sine at 0.5 peaks near 1.30 and clips; at 0.25 it peaks near 0.57, and with punch 0.6 about 1.25. [`sfxr.js:765`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L765)

- Solves: Clipping comes from punch and volume, and can be predicted. (Computed from the code.)
- Check: wave.clipping must be 0; set sound_vol from 2*(exp(v)-1)*(1+2*punch) &lt;= 0.9.

### Frequency slider to Hz

Hz = 3528*(v*v + 0.001), so v = sqrt(Hz/3528 - 0.001). 440 Hz is 0.3517, the top is about 3.5 kHz. Envelope stage seconds = v*v*100000/44100. [`sfxr.js:892`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L892)

- Solves: An agent can ask for a pitch and a length instead of guessing sliders.
- Check: Render the tone preset and measure.

### A frequency floor ends the sound early

If p_freq_limit > 0 and the sliding pitch reaches it, the render stops, before the envelope is over. So the envelope sum is only the longest possible length. laserShoot sets this floor. [`sfxr.js:665`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L665)

- Solves: The kit's length formula overstates these sounds.
- Check: Compare sample count with the envelope sum.

### Retrigger and one-step arpeggio

repeat_speed r gives a restart every floor((1-r)^2*20000)+32 samples of pitch, duty and arpeggio, while the envelope runs on. The arpeggio is one jump at floor((1-s)^2*20000)+32 samples: period *= 1-m*m*0.9 (m>=0) or 1+m*m*10. m=0.7454 is an octave up, m=-0.3162 an octave down. [`sfxr.js:586`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L586)

- Solves: Two cheap tricks behind coin, alarm and power-up sounds, easy to write in your own synth.
- Check: Spectrogram shows the steps at the computed times.

### Whole synth is a short per-sample recipe

Per 44100 Hz sample: period *= mult; mult += slide2; period can get vibrato 1+sin(phase)*depth. Run 8 sub-samples: wave(phase/period), then low-pass (v += (x-y)*w; v -= v*damp; y += v), then high-pass (h += y-prev; h -= h*hw), then add a copy delayed by the flanger offset, times the envelope; average the 8. w = lpf^3*0.1, damp = min(0.8, 5/(1+20*res^2)*(0.01+w)), hw = hpf^2*0.1 held in [1e-5, 0.1]. Envelope: linear up, 1+2*punch down to 1, linear down. [`sfxr.js:712`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L712)

- Solves: Enough to write a seeded, dependency-free effect generator of your own.
- Check: Compare spectra with jsfxr for non-noise presets.

### Noise is 32 random values per period

The noise wave reads a table of 32 random numbers across one period and refills it at each wrap, so base frequency sets the noise colour: low gives rumble, high gives hiss. [`sfxr.js:739`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L739)

- Solves: One knob turns the same generator into engine, explosion or wind grain.
- Check: Sweep base_freq on noise and look at the spectrum.

### Square is 6 dB quieter than the other waves

Square is generated at plus and minus 0.5; saw, sine and noise span plus and minus 1. [`sfxr.js:728`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L728)

- Solves: Swapping wave type changes loudness.
- Check: Peak of the same parameters with wave_type 0 and 1.

### mutate() is unbounded and unseeded

Each listed parameter moves by up to 0.05 with a coin flip, with no clamp, and one of them (p_vib_delay) does not exist and becomes NaN. For takes, jitter only pitch and decay with your own seeded numbers and clamp. [`sfxr.js:453`](https://github.com/chr15m/jsfxr/blob/b7b6aa27d62f8f356db267276bf54b451555c49d/sfxr.js#L453)

- Solves: Variants can leave the valid range and cannot be rebuilt.
- Check: Assert every p_ value is finite and within [-1,1] after mutation.

## What nobody has read

- e2e-tests.js, playwright config: UI tests
- sound editor web UI files not in the map: not mapped

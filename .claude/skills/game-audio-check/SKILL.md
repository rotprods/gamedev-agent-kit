---
name: game-audio-check
description: Use when a sound effect, a music loop or a voice line is about to be called done, or when a loop clicks, a sound is too loud or too quiet, a sound starts late, or steps sound mechanical.
---

# Check a game sound

You cannot hear. A file that exists is not a sound that works. Guide with the method:
`docs/guides/game-audio.md`.

1. Decode the file that ships to PCM WAV: `ffmpeg -i x.ogg -c:a pcm_s16le x.wav`. If the game makes its sounds while it runs, write each one to a
   16 bit WAV with the same code that the game uses.
2. Measure it. The program needs only Python. `$SKILL` is the folder of this file:

   ```bash
   python3 $SKILL/scripts/check_wav.py --max-lead-ms 10 hit.wav
   python3 $SKILL/scripts/check_wav.py --loop --frames 768000 music.wav
   ```

   For a loop, `--frames` is `bars * beats * 60 * rate / bpm`. **Never test a loop without it**: without it, the
   program caught 20 of 100 bad cuts of a drum loop.
3. Read the exit code and each FAIL line. `--lufs` is a target for the whole mix, not for one effect.
4. Record the output of the engine too. Its decoder can add silence that the file does not have, and sounds that pass alone can clip
   together. In a browser, replace `AudioNode.prototype.connect` before the page loads, so that what goes to the destination also goes to a
   node that records. Measure the delay of that recorder first, with a sound whose start you know: ours added 29 ms.
5. Say what you measured, and that nobody has listened until a person has. Ask a person to listen, in the game.
6. Keep one line for each file, or one for the code that makes them: source, licence, date. Do not imitate the voice of a real person.

## Limits

It reads 8, 16, 24 and 32 bit PCM, not float. Python before 3.12 refuses some 24 bit files: write 16 bit. Silence at the start is what
stays 40 dB under the peak, or under -60 dBFS. It does not hear harmony, rhythm or a jump of reverb. The limit for a
click was set with made up signals: real music can give a false alarm. It is slow with long files.

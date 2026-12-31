---
name: make-game-audio
description: Use when a game, prototype or trailer needs sound effects, music, ambience or spoken lines, or when somebody mentions jsfxr, ACE-Step or Kokoro. To check a finished file use game-audio-check.
---

# Make game audio

## 1. Write the event table first

One row for each thing that sounds: id, kind, trigger (in a film, the second, read from the motion), strength, loop or not, mono or stereo, number of takes, and most voices at once. The
game reads the same table.

## 2. Choose the source

| Need | Use | Watch for |
|---|---|---|
| Retro pickup, jump, hit | jsfxr | Ask for 16 bits: the default is 8. Use a rate of 44100 or 22050, not 48000. Save the JSON and the WAV |
| Whoosh, impact, bed | Your own code with a seed | Finite, not silent, exact length |
| Real steps, doors, cloth | CC0 recordings | Synthesis is weak here. If you have no recording, make one from filtered noise and a short low tone, and mark it "placeholder" |
| Music | ACE-Step 1.5, local | Lyrics "[Instrumental]" for a bed. The tempo is only a hint: measure it |
| Voice | Kokoro, local | Lines under 300 characters. A long one is cut without a message |

Settings, first run risks and licences: [game audio](https://github.com/rotprods/gamedev-agent-kit/blob/main/docs/guides/game-audio.md). Installing and downloading models needs a yes. Never
imitate a real voice. Recording an actor needs written consent.

## 3. Order

1. Placeholders in the game, and fix the timing with them.
2. Final sounds: 4 to 8 takes for steps and hits, picked at random but never the same twice, pitch ±5 %, level ±2 dB.
3. Loops: a whole number of samples, the tail faded into the head. Test the file that you ship: in our test, AAC and Ogg Vorbis came
   back with another length.
4. Levels: music 6 to 9 dB under the voice. Set limits of voices for each group, and say who loses. Write
   a starting peak for each group in the event table, so that the balance is a choice and not an accident.
5. One line for each file: source, version, prompt or numbers, seed, date and licence.

## 4. Accept it

- [ ] Decode each file that ships to 16 bit WAV (`ffmpeg -i x.ogg -c:a pcm_s16le x.wav`). `game-audio-check` passes on it, with
  `--loop --frames N` for loops
- [ ] In the game, each event of the table makes a signal near its cause. Start with a window of 20 ms, and write the one you used
- [ ] 100 sounds in one second: record the **sum** that leaves the game. No sample is over full scale and the important one is still there.
      Files that pass one by one can clip together: the first game made with this skill reached 1.25, and 0.85 after the fix
- [ ] Each voice line, turned back into text, matches the script
- [ ] A person listened on a phone speaker and on headphones

With no game yet, mark the lines about the game "not run". An agent can measure sound. It does not approve how it sounds:
without a person, write "not heard".

## Status

The settings were read in the code of each project. We measured loops and loudness with ffmpeg, and did not run the three generators. One
agent made steps, a door and an ambience loop with this skill and its own code: the files pass, and nobody has heard them.

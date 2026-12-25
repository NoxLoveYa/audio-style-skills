# Does it match?

You check what can be read and measured. A person checks what can be heard. Keep the two apart in every report.

## What you can check

1. **Words:** each word of the request. Which file or choice answers it?
2. **Source:** do title, tags and description of each file really say this material? "Door" may be a car door, a game door or a band.
3. **Start:** silence in front, onset where the picture needs it.
4. **Length and end:** cut off, or ringing into the next thing?
5. **Set:** loudness and brightness of neighbours side by side. Look for the one that stands out.
6. **Peaks** under the ceiling, no flat tops.
7. **Density:** sounds per ten seconds, layers at once, longest gap. Against the reference if you have its numbers.
8. **Loop:** the join, and anything in it that will be recognised the third time round.
9. **Small speaker** and **hiding:** the two measurements below, for each sound that carries meaning.
10. **Limits** from the direction line: where the highs stop, bass, room. Kept?
11. **Rights:** every file with a record. `credits` fails when one is missing.

A spectrogram (command in `audio-sources/references/searching.md`) shows hum (steady lines), clicks (thin
verticals), hiss (an even haze), a lost top from strong compression (a hard edge at one frequency) and speech you did not expect. It does
not show beauty.

## What does a phone leave of it?

Speakers of that size typically fade below something like 800 Hz. No phone needed for a first answer: take the bass away and compare a
sound with its neighbours.

```text
ffmpeg -i press.wav -af "highpass=f=400,highpass=f=400,volumedetect" -f null -
```

- Read `max_volume` for short sounds, `mean_volume` for beds or for files of equal length. Run it once with `volumedetect` alone: the
  difference is what gets lost. For one moment of a mix put `-ss 3.20 -t 0.15` before `-i`.
- 400 Hz is a mild test, not a picture of one phone. It ranks sounds; it does not say how they sound.
- In one film the most important press came out weaker than ordinary taps, since it lived at 80-200 Hz. A short knock around 600-1200 Hz
  on the same start repaired it. In one game set a boiler loop fell by 17 dB.
- A big fall is fine for a rumble nobody needs. For a sound that says something, add a part in the middle instead of turning up the bass.

## Does something hide it?

What sounds at the same moment in the same band hides the quieter one. Loud low sounds also cover what lies above them. You notice it by
measuring, in the band where the sound lives and during its start, the sound alone and then all the rest without it:

```text
ffmpeg -ss 3.20 -t 0.10 -i press_alone.wav -af "highpass=f=600,lowpass=f=1200,volumedetect" -f null -
ffmpeg -ss 3.20 -t 0.10 -i all_but_press.wav -af "highpass=f=600,lowpass=f=1200,volumedetect" -f null -
```

Both files run from the start of the film; a mix script makes them by leaving lines out. If the rest is as strong or stronger `(?)`, count
the sound as covered. Another sign: `measure` finds no onset at that moment in the mix. Then, in this order:

1. **Drop** the other sound, if it only decorates.
2. **Move** one of them by a few frames, if the picture allows it.
3. **Thin out:** fewer instruments, or a dip in that band while the sound plays.
4. Only then make it louder.

## Let them listen

- `page` builds one file with every candidate: play, loop, keep / change / drop, notes. They send back the feedback.
- **In place** beats alone: over the picture, under the music, in the game, on the device people will use. Phone speaker and headphones
  both.
- `page` plays only sound. For a film, lay the video with the mix in it beside the page:
  `ffmpeg -i film.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k film_mix.mp4`
- Two or three candidates per place, different in an **idea** (wood against cloth), not in decibels. Same loudness, or the louder one
  wins.
- Say what to listen for, one thing per round. "Does the lid feel heavy?" gets a better answer than "any thoughts?"
- Give them the picture words, not studio words.

Good questions:

- What do you think is making this sound?
- How big is it? Near or far?
- Which one would annoy you by the tenth time?
- Where did you notice the sound instead of the film?
- What would you take out?

## When it is close but wrong

| They say | Look at |
|---|---|
| "cheap" | known stock sounds, a different room per file, clipped tails, too many whooshes |
| "generic" | nothing specific to this product; swap one sound for a real detail of it |
| "stuck on" | wrong room, starts too early or late, same loudness as the voice |
| "fake" | one single layer, no room, the same take twice |
| "thin" | only highs; missing body, or played on a small speaker |
| "I did not hear it" | hidden by a neighbour, or all in the bass: the two measurements above |
| "muddy" | long low tails overlapping; shorten before you filter |
| "harsh" | much energy in the upper middle, very sharp starts, too many at once |
| "late" | silence at the start of the file, slow attack, output delay of the device |
| "busy" | remove sounds before lowering them |
| "empty" | room tone missing, or the music stops without a reason |
| "childish" | bouncy pitch slides, bells, major key; remove one of them |
| "annoying" | how often it plays comes first, then brightness, then loudness |

Change the **three largest** things, then play it again. For "something is off", offer versions that each go one clear way: heavier,
drier, fewer.

## Report

Four short lines: what was asked; what was measured, with numbers; what was chosen from words only; what a person still has to hear.

For example: "Eight door files, all starting within 12 ms and within 3 dB of each other. Chosen by title and tags, two of them have a
short description only. I have not heard them. Please check on the page whether door 3 is wood."

Their "yes" beats a remaining item on your list. Their "something is off" beats good numbers.

## Enough

Stop when the leftover differences are wanted, or smaller than what they would notice in use. Nobody hears a tap alone, in a quiet room,
twenty times. Test it where it lives.

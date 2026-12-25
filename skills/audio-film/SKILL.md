---
name: audio-film
description: "Sound for launch films, app and product videos, trailers, reels and store previews: a spotting list from the edit, one idea for the sound, where music leads and where effects lead, silence before the turn, hits on the picture, the ending on the name, voice, loudness for web video and a muted version. Use when a video needs music, sound effects, a mix, or sound that fits the cut."
metadata:
  opencode/autoinvoke: false
  audio-style-skills: true
---

# Sound for launch films

Pointers, not rules. Load one page of `audio-styles`, and `audio-music` for a track.

## One idea first

Write one sentence that could only belong to this film: "Every sound is made on the same wooden table." "The app's own send sound grows
into the music." If the sentence fits any product, look again at the product.

## Spotting list

Go through the edit, or the storyboard, and write a row for each moment that **means** something:

| Time | Picture | Sound's job | Lead | Sound | File |
|---|---|---|---|---|---|
| 0:03.20 | finger presses button | first touch, start of the story | effect | thumb on clay, small thup | - |
| 0:11.00 | old way fails | drop | silence | room only, 0.6 s | - |
| 0:27.10 | name appears | arrival | effect, music rings | the thup again, larger | - |

- Take times from the edit file: frame number divided by frame rate gives seconds. If code makes the picture, let it export its events
  with time, kind, place and force. In one stop-motion trailer this worked very well.
- Mark each row **needs** or **nice**. Make the first group, then have it listened to. Often it is enough.
- A cut alone is no reason for a sound. A group of moving things gets one gesture.

## Who leads

| Part | Often leads | Why |
|---|---|---|
| opening | one effect, or silence | a small true sound makes people curious |
| explaining | voice, or music with few accents | the eye is reading |
| showing the product | effects of touch and result | proof |
| the turn | silence, then either | contrast |
| ending | one hit or motif | memory |

When effects lead, thin the music out there: fewer instruments beats lower volume. When music leads, drop effects that only decorate.

## Silence before the turn

Stop music and room 0.3-1 s `(?)` before the thing that matters. Let the last tail die. Do it once in a short film. In a feed, a long gap
in the first seconds seems broken.

## Hits on the picture

- The visible **contact** or arrival is the point, not the start of the movement.
- Files have silence or a soft attack in front. `measure` gives the onset: place the file at *moment minus onset*.
- Expert viewers noticed sound from about 45 ms early or 125 ms late (ITU tests). A frame lasts 41.7 ms at 24 a second, the usual film
  rate, and 33.3 ms at 30: aim for the frame, and prefer one late to one early.
- **The most important sound** gets a gap in front, its band to itself, and a part that a phone can play. Measure all three:
  `audio-direction/references/match-check.md`. In one film the main press came out weaker there than ordinary taps, because it lived at
  80-200 Hz; a short knock around 600-1200 Hz repaired it.
- Music: let two or three big moments fall on a bar line, not every cut on a beat. Move the cut, the start of the track or the tempo (see
  `audio-music`).

## End on the name

The name wants its own gap, one sound, and a second or so `(?)` to ring: a motif heard earlier in small, or the product's real sound.
Check that the file does not cut the last tail.

## Mix and loudness

- Three **stems**, each as long as the film: effects, voice, music. Let **one script** build them from the event list (file, moment, level),
  so that a new edit is one more run. FFmpeg line: `audio-sources/references/searching.md`.
- Order of care: voice, the sound that carries the story, music, the rest.
- Music under a voice: thin the middle, or lower the music stem. To start with, music at least 10 LU below the voice and ambience 15,
  from a listening test for television. People who hear badly need more: WCAG's 20 dB, written for speech recordings without a picture,
  shows the direction.
- YouTube turns louder videos down to about -14 LUFS and does not turn quiet ones up; for most other feeds we found no figure. Aim near
  -14 LUFS integrated, true peak at or below -1 dBTP. A film with real silence may read lower: do not crush it.
- Television: ask for the broadcaster's sheet; EBU R 128 uses -23 LUFS.
- Measure the exported video, not the project.

## Muted, small, and elsewhere

- App Store previews run up to 30 seconds and start muted; many feeds do as well. The story has to work without sound.
- Captions: speech, and sounds that carry meaning.
- Shorter versions need their own ending, not a fade.
- Rights: advertising is commercial use; see `audio-sources` before anyone loves a track. A free licence does not prevent an automatic
  copyright claim: keep the proof.

## Hand over

The video with the mix in it, the stems, the spotting list with file names, credits. Then ask: "Which moment do you remember, and
what did you hear there?"

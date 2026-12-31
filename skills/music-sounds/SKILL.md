---
name: music-sounds
description: "How to build the sounds of a track, part by part, in any style: 808s and basses, leads that sing, chords, pads, plucks and arpeggios, drums and hats, and pitched, crushed or chopped voices. What each part does, the step that makes the sound, settings for Serum, Vital and FL Studio with free replacements, how parts share the space, what goes wrong and what to measure. Use when someone asks how to make a sound or when a part is weak."
metadata:
  opencode/autoinvoke: false
  audio-style-skills: true
---

# Sounds, part by part

Pointers, not rules. The style decides **which** sound, these pages **how**. Load one or two.

| Part | Its job | Load |
|---|---|---|
| 808, sub, bass | weight, the root of each chord, half of the groove | `references/bass-and-808.md` |
| Lead | the thing they hum | `references/leads.md` |
| Chords, pads, plucks, arps | colour, width, motion in the middle and top | `references/chords-and-plucks.md` |
| Drums, hats, fills | where the body moves | `references/drums.md` |
| Voice as a sound: high, crushed, chopped | a face, a hook, a joke | `references/voices.md` |
| A part rendered, chopped, reversed, grained; sampling a recording | glitter, ghosts, a second hook | `references/resampling.md` |
| The synth patch itself, and layers from one roll | the material | `references/synth-patches.md` |

## What every synth sound is made of

1. **Source:** sine is pure weight, saw is full, square is hollow and gamelike, noise is air. A wavetable moves between shapes.
2. **Copies:** unison and detune make width. More copies, less punch.
3. **Filter:** takes away. An opening filter wakes up, a closing one calms down.
4. **Shape in time:** pluck, stab, pad and lead can be the same wave with another envelope.
5. **Movement inside the note:** LFO on filter, wavetable or sync, glide, vibrato. **Without it you hear a preset.**
6. **Dirt:** distortion adds harmonics, so a low sound can be heard on small speakers. Before a filter it is smooth, after it is rough.
7. **Space:** short and small for rhythm, long only for what may blur.

## The step that people miss

- **Record it and treat it again.** A sound printed to audio is the same on every hit and can be crushed, cut and pitched a second time.
  Most sounds that seem impossible went through this twice: `references/resampling.md`.
- **Notes make sounds.** Overlaps, very short notes and gaps do as much as the synth: `references/leads.md`.
- **Layers have jobs.** One for weight, one for character, one for width. A layer that nobody misses when it is muted goes out.

- **One idea, several sounds.** Copy the same notes to two or three synths before you write another part.

## Pumping

Synths and bass drop in level at each kick and swell back. It makes room for the kick and is the groove of most dance music. It shows as a dip
once a beat: in one dance rap track about 30 dB, for a tenth of a second.

- **With an LFO on level** (Vital, Serum): synced to 1/4, starts at the bottom, up within a quarter of the beat, then flat. Exact, no kick needed.
- **With a compressor** that listens to the kick (sidechain), or a volume tool on the mixer (Gross Beat in FL Studio).
- Pump everything but drums and voice, the bass most. A little is glue, a lot is the style.

## How parts share the space
| Range | Owner |
|---|---|
| under 60 Hz | the sub or 808 alone |
| 60-120 | kick or bass: one leads, the other ducks |
| 120-500 | body of bass and chords; most mud lives here |
| 500-2,000 | lead, voice, what a phone plays |
| 2,000-6,000 | attack, bite; tires quickly |
| over 6,000 | hats and air |

High-pass everything that is not bass, about an octave under its lowest note.

## Numbers in these pages

Settings marked *(tutorial)* were read off a producer's screen, *measured* ones come from their sound, once each. All others are starting
values. A knob is right when it sounds right, and that is for a person to say.

Programs: Serum is paid, **Vital** is a free relative with wavetables, sync, LFOs and glide. Xfer **OTT** and Tritik **Krush** are free.
With `music-production` the same ideas become fields of its project file; see its `electronic-sounds.md` and `processing.md`.

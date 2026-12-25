# Retro: chips and old consoles

## Touchstones

Chip: Super Mario Bros., Mega Man 2, Tetris on Game Boy, Commodore 64 music. FM: Sonic the Hedgehog, Streets of Rage 2. Sampled: Super
Metroid, Chrono Trigger, then PS1 games such as Silent Hill, Resident Evil, Wipeout. Homages: Shovel Knight, Celeste, Undertale.

Three different sounds share the word "retro". Ask which: **beeps**, **metallic FM**, or **short dull samples**.

## At a glance

- Few voices. A new sound often steals one from the music.
- Hard starts, simple shapes, pitch that slides or steps.
- No real room, or one cheap echo for everything.
- Limits you can hear: same noise, same few waves, everywhere.

## Material and source

| Machine | What it had |
|---|---|
| NES | 2 pulse waves, 1 triangle, 1 noise, 1 channel for crude samples |
| Game Boy | 2 pulse, 1 short user-drawn wave, 1 noise |
| Commodore 64 (SID) | 3 voices, four wave types, envelope each, a filter |
| Mega Drive / Genesis (YM2612) | 6 FM voices of 4 operators; the sixth can play samples instead |
| SNES | 8 sampled voices, 64 KB of sound memory, output at 32 kHz, an echo |
| PS1 | 24 sampled voices, 512 KB of sound memory, 44.1 kHz, a hardware reverb; also music straight from the disc |

What the memory means (our arithmetic): all SNES samples together lasted under 4 seconds at full rate. On PS1 it was about 20 seconds at
44.1 kHz, or 80 at 11 kHz, before the reverb took its share. So samples were cut short, stored dull, looped and reused.

- **Chip effects are usually made**, not found: a jump is a rising pulse, a coin two quick notes, an explosion falling noise. Any chip
  tracker or effect generator does it.
- **PS1 and SNES effects** start as real recordings: a door, a boot, a chain. Then mono, a lower sample rate, a short cut, one shared
  reverb.
- Search: "8-bit coin", "chiptune jump", "retro explosion"; for sampled consoles the real thing: "wooden door close", "boot concrete
  step", "metal latch".
- Leave out: arcade-hall recordings, "8-bit" pop covers, modern synths labelled retro, rips from real games (often uploaded with a free
  licence that the uploader could not give).

## Envelope and space

- Chip: instant start, volume in steps, abrupt end. Most effects under half a second `(?)`.
- **PS1 is a treatment. Say it in numbers** when you name the sound: mono; a sample rate such as 11-22 kHz `(?)`; packed to 4 bits a
  sample (ADPCM), the only sample format of its sound chip; cut short; one shared reverb behind it. In one game set
  "PS1" was first read as "dull", and the top was turned down: that gives a muffled modern sound. Command:
  `audio-sources/references/searching.md`.
- Heavy bit crushing says "effect", not "console".
- The same reverb on everything is right here.

## Pitch and music

- Chip harmony is suggested by fast broken chords, since few voices are free. Melody carries the piece; the triangle is bass and drum at
  once.
- Effects borrow notes from the tune's key.
- PS1 music is either sampled instruments played by a sequence, or full recorded tracks from the disc. Late 90s breakbeats and pads are as
  true to the machine as orchestra.

## Silence and density

- Two or three things at once. When a big effect plays, let a music voice drop out: this is how it was, and it still mixes well.
- Horror on PS1 lived from very few sounds in a lot of nothing.

## In a film / game / interface

- **Film:** chips work as punctuation over a modern mix. A whole minute of raw pulse waves tires; a filter on the top or real drums help.
- **Game:** faithful or homage? Faithful keeps the voice count and cuts sounds off. Homage keeps the waves and lets everything ring.
- **PS1 footsteps and doors:** two to four short mono takes per surface, clearly different from each other, slight pitch changes, one room
  for the whole level, added by the engine rather than baked into the files. A metal door keeps its ring in the middle, or it turns into a
  boom. In Resident Evil each door is a scene of its own: a door, black around it, and the clean sample
  of a handle being turned. So keep handle, hinge and thud separate, with gaps. Load `horror-dark.md` for when to play them.
- **Interface:** one or two notes. Pulse waves are piercing on headphones; keep them low in level.

## Drift

- Long shimmering tails and wide stereo: synthwave or modern pop.
- Clean, full-range samples in a PS1 scene: a modern game with old pictures.
- Tape hiss and wobble belong to `cosy-lofi.md`, not to chips.
- Everything crushed equally: a filter on top, not a machine underneath.
- Mixed machines, FM bass with NES noise and SNES strings, read as "generic retro". Fine if that is wanted.

## Check

Measure: length, channels (mono for effects), brightness (PS1 samples clearly darker than the originals), loudness of the set. In a
spectrogram an 11 kHz sample has nothing above about 5.5 kHz.

Ask: "Which console do you think of?" "Is it old, or only bad quality?" "Does it still please after two minutes?"

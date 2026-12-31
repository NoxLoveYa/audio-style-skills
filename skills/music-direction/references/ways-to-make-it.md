# Ways to make it

| Way | Good for | Weak at |
|---|---|---|
| **They build it** in FL Studio, Ableton, Logic, with your recipe | learning, their own sound, singing over it, exact synth sounds | your time to a first file |
| **Codex Sound** (OpenAI, online) | a finished instrumental in one go, live-band feel, several ideas to choose from | exact notes, exact tempo and loop points until measured, one phrase changed |
| **`music-production`** (local, notes written by you) | exact tempo, loops, stems, MIDI, changes to one bar | sound-led styles that live from one special patch; anything sung |
| **Found track** | today, real players | fitting a cut, being the only one who uses it |

Before you make a file, resolve the project's choice: `audio-direction/references/generation.md`. A named way overrides it for this task.
A recipe or an answer needs no choice. Found tracks: `audio-music` and `audio-sources`.

They mix well: chords and tune as MIDI from `music-production`, played by their own synth. Or a generated band with their own lead on top.

## A recipe for a person

- Order it as they will click it. One action a line, the setting in it.
- Name the **one step that makes the sound**, and say why. "Record it, then crush it a second time" is worth more than twelve knobs.
- Give a number where you have one and say where it comes from: read off a screen, measured, or a starting value. "About a third" is honest.
- Name a free tool beside each paid one. Usual pairs: Serum and **Vital**; a multiband compressor and Xfer **OTT**; a bitcrusher and
  Tritik **Krush**. Check that it is still free.
- Say what goes wrong: "If it gets muddy, the reverb is on the bass."
- End with a test they can do by ear: "Mute the drums. Can you still nod to it?"
- Octave names differ. FL Studio calls middle C **C5**; Ableton calls it C3; many others C4. Give the frequency too when it matters: middle C
  is 262 Hz.

## A prompt for a generator

One paragraph of traits. No artist, song or game, also not as "in the style of". Order: use, style, tempo and key, groove, the band or
sounds, the tune, form, space, what to leave out.

> Instrumental loop for a game menu. Bright major-key melodic trap, 150 BPM, G major, half-time drums. Detuned saw chords with sevenths,
> struck again on every eighth. A very high chip-like pluck runs up and down the chord in sixteenths. Two sliding square leads answer each
> other in short phrases. Distorted 808 on the root notes. Eight bars, the second four with one change, no intro, no riser, no ending.
> Dry, wide, loud. No vocals, no guitar, no strings.

- Say what plays **at the start and the end**, or you get a fade.
- Two or three takes with different **ideas**, not three of the same.
- Then measure: tempo, key, length, start, loudness. A generator says 120 and plays 118.6 `(?)`: find out before you cut a loop.
- Cut the loop on bar lines: length = bars x 240 / BPM. Export WAV or Ogg, since MP3 adds silence at the join.

## A brief for a composer

The table in `audio-music`, plus the reference with time codes and what you take from each, delivery (stems, loop points, tempo map), rights
and the number of rounds.

## Files

New versions get new names. Keep the project file, the stems and the prompt or recipe beside the result, so that "the same but slower" is
possible next month.

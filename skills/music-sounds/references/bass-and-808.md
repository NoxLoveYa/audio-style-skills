# Bass and 808

An **808** is a drum that became a bass: the long, tuned boom of a drum machine from 1980, today usually a sine with a hard start and
some dirt. It plays the root notes and is kick and bass in one.

## Which bass

| Sound | Made of | Lives in |
|---|---|---|
| Clean 808 | sine, falling start, long tail | plugg, soft trap |
| Distorted 808 | the same plus a rough layer, crushed | rage, hard trap |
| Sub | sine or triangle, no start | house, pop, under anything |
| Reese | two or more detuned saws, slow beating, filtered | drum and bass, dark trap |
| Picked, slap, upright | a real string and a real hand | funk, jazz, rock |
| FM or square bass | hollow or metallic, short | synthwave, chip |

## A clean 808

1. A sine. Pitch envelope from a few semitones above down to the note in 50-200 ms. In one rage beat we *measured* about 3 semitones in
   0.2 s; a short, larger fall gives a click like a kick.
2. Level: instant start, a tail as long as the gap to the next note.
3. A little saturation, so that it has harmonics.
4. **One note at a time.** Let each note cut the last one, or two low tails blur.
5. **Tune it.** Find the sample's note and tell the sampler. An 808 out of tune with the chords makes the whole beat sound wrong.
6. Slides: overlap two notes with glide on, at the end of a phrase, not on every note. In rage they are rare; drill lives from them.
   In FL Studio the slide notes of the piano roll work only in its own instruments, such as the Sampler, not in VST ones.

## A distorted 808 with growl

As one producer does it in Serum 2 and FL Studio *(tutorial)*:

1. **Three layers.** A: sine, 3 octaves down: the weight. B: a rough wavetable, 2 octaves down: the growl. C: a rougher one, 5 semitones
   down: the bite. No unison.
2. **Movement.** One LFO moves C's wavetable up and down in a quarter note. A second, as a one-time envelope, turns C's sync knob up at the
   start of each note.
3. **Inside the synth:** Tube distortion, drive about 77 %, full mix; a little Hyper.
4. **On the mixer:** a waveshaper bent upward (half in, three quarters out), OTT at 36-45 %, then an equaliser: about -2.5 dB at 400 Hz,
   soft cut from 12 kHz.
5. **Record one long C.** Put the recording back as a sample.
6. **Again:** a little reverb, OTT at 35 %, record, normalise. Done.

Step 5 and 6 are what makes it: the movement is frozen and every hit is the same.

*Measured* there: loudness rose by about 13 dB, while about 98 % of the energy stayed under 120 Hz. So the growl is a thin layer on a
sine. If the sine is gone after distortion, split: distort a copy with the lows cut, keep the sine clean beside it.

## What it plays

- Roots, in the rhythm of the kick or instead of it. Leave the snare alone.
- Few changes make it hit. A bar with one to three notes is often stronger than one with eight.
- **Change off the bar line:** a note that starts on beat 4 and holds into the next bar pulls the loop forward. Grids: `music-rage`, its
  `drums-and-808.md`.
- Two 808 samples that take turns, one a bar or one a section, keep a short loop alive.
- In the high octave for one note, as a fill.
- Range: mostly 31-55 Hz in rage beats we measured, a little higher elsewhere `(?)`. A song in E or F
  sits well; in C you choose between very low and rather high.

## With a kick

One of the two owns the start. Either the 808 has its own click and there is no kick, or the kick plays and the 808 dips for 50-100 ms
`(?)` (sidechain). Both at full level cancel out or clip.

In FL Studio: select the kick's mixer track, right-click the send switch on the 808's track, "Sidechain to this track". On the 808's track, Fruity
Limiter in COMP mode with that input as sidechain; lower the threshold until it ducks, short release.

## Goes wrong

| Sign | Cause |
|---|---|
| boomy mud | overlapping tails, reverb on the low part, two basses |
| disappears on a phone | no harmonics; add dirt in the middle, not level |
| flabby | tail longer than the gap, no fall at the start |
| fights the chords | out of tune, or chords too low |
| loud but small | the crushing ate the sine |

## Check

Measure: the strongest bass note of each bar against the plan, energy under and over 120 Hz, mono under 120 Hz, what is left over a
400 Hz cut. Ask: "Do you feel each hit, or one long rumble?" On headphones **and** a phone.

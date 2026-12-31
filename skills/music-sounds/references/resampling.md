# Render it, then play it again

Turning a finished part into audio and treating it as new material: chop, reverse, change pitch, scatter into grains. In about 200 beats of one
rage producer this came back again and again, most in the cloud and Nettspend beats, and it gives glitter no preset has.

**Whose sound?** Your own part, your own recording, or a sample whose licence allows it. A clip from a video or an old song belongs to somebody, the
recording **and** the tune, also when it is reversed and unrecognisable. For a game or anything sold: only what is cleared.

## The moves

| Move | Gives | Values seen |
|---|---|---|
| Pitch the loop | another colour, sometimes another mood | -100, -200, -300, -500 cents; +200, +300, +400 cents |
| Reverse | swells, breath, a dream | with "normalize", then laid under the part it came from |
| Chop | a new tune from an old one | slices of a half beat to half a bar |
| Half speed | a ghost, an octave lower | on arpeggios |
| Grains | sparkle, dust | an octave up, 1/16 or 1/32 grid, only **20-40 % mixed in** |
| Gate, stutter, step effects | rhythm in a held sound | ramp or square shapes at 1/4 or 1/8 |
| Bounce the lot, chop once more | "bounce", glue | the whole melody, just before the drums come in |

100 cents is a semitone. After changing pitch, check the key against the 808.

## Chop your own loop

1. Render four bars of the melody, dry or nearly.
2. Load it into a slicer (Fruity Slicer in FL Studio, Simpler in Ableton, any sampler). Slice by beats or hits.
3. Forget the original order. Play the slices from the piano roll:
   - **Stairs:** neighbouring slices upward, one after the other.
   - **Stutter:** the same slice two or three times, short.
   - **Two in turn:** two slices back and forth in eighths.
   - **Leaps and a landing:** far apart, then one long slice.
4. Make one bar and repeat it; change the end.
5. Drop it 2, 3 or 5 semitones, or take a slow second chop, and put it beside the original at half its level.
6. Fade each slice 3-10 ms if it clicks.

## Sample any recording: the whole method

As one tutorial shows it *(tutorial)*, from a phone clip of someone singing at a piano:

1. Load the clip. Stretch it to the tempo.
2. **Pitch down 2 semitones. Reverse.** Now it is a texture, not a song.
3. **Grains:** an octave up, length about 130 ms, grid 1/16, 20 % mixed in. Then a second granular effect as a space.
4. Loop the best part four times.
5. Lay a voice over it, chop that voice: a stutter between two neighbouring slices onto a longer hit, a short low pickup, a run up.
6. **Real things under it:** short repeated strings, a few long cello notes, a detuned bass with two long notes. They make the haze sound like a
   record.
7. **Render everything, chop once more** for bounce. Take the live parts out.
8. Drums last, with the melody ducking under the kick.
9. The live parts, with an effect rising into the drop, are now the intro.

## Ghosts from one recording

Several layers from the same loop always fit together: one a semitone or two off with heavy effects as a transition; one an octave down and reversed as
a bed; one reversed at half speed for the break. That is a whole arrangement from four bars.

## Tools

- **Grains:** imagiro Autochroma is the one seen most (40 dollars, with a demo). Free: Ouaricon Grain Scatter follows the tempo and keeps grains in a
  scale; Granular 1 by Little Fish Audio is based on Clouds.
- **Step effects:** Effectrix 2, ShaperBox 3, Infiltrator, Arturia Efx Fragments and Efx Motions were seen, all paid. In FL Studio, Gross Beat or a
  volume automation do much of it.
- **Without plugins:** reverse, pitch and slice are in every program. In a script FFmpeg does `areverse`, `rubberband=pitch=0.89` (2 semitones down) and
  `atrim`.

## Goes wrong

| Sign | Cause |
|---|---|
| mush | rendered with reverb, or grains over 50 % |
| out of tune | pitch moved, bass did not |
| random | slices without a repeated bar |
| recognisable song | that is a rights problem, not a style |
| only noise | every part treated; leave one plain |

## Check

Mute the original: does the chop stand alone as a tune? Ask: "What was this before?" The best answer is "no idea, but it fits".

# Synth patches: what working ones have in common

Eleven presets for rage beats could be read off the screen, in Serum and Serum 2: leads, plucks, keys, a bass. None is copied here. What they **share**
is worth more, and Vital can do nearly all of it.

## The pattern

| Found | How often | Why |
|---|---|---|
| A **noise layer**, mostly mains hum | 8 of 11 | dirt and a feeling of cable; kept low, it makes a clean wave sit in a mix |
| Low-pass filter, mostly 12 dB per octave | 9 of 11 | takes the hiss off, keeps the buzz |
| A buzzy wavetable as a main voice | most | richer than a saw, still one voice |
| A second wavetable **an octave down**, or two | 4 | body without another track |
| One oscillator bending the other (FM or ring modulation) | 3 | metal, bark |
| An LFO in time, 1/4 most often | about half | the part pumps or gates by itself |
| Very short release, 3-30 ms | 7 of the 8 read | notes stop dead; that is the rhythm |
| Attack about 0.5 ms | 5 of the 7 read | hits at once |
| Reverb, long tails | none read | staying dry keeps fast notes clear |

## Four starting points

**Pluck.** Wavetable, plus a quiet triangle or a short sample. Low-pass 12. Attack 0.5 ms, decay 280-600 ms, sustain nothing to -30 dB, release 15 ms.
A little hum. Several notes at once allowed. Up two octaves it is a chime, down one it is a bass pluck.

**Gated lead.** Buzzy wavetable an octave down, a second one bending it. Mono and legato. Decay 1 s, full sustain. An LFO drawn as a **square**, or as
falling ramps, at 1/4, on the level `(?)`. Hold one note: the synth plays the rhythm.

**Dirty lead.** Wavetable an octave up, 6-7 voices, hum. A soft low-pass, 6-12 dB. Attack up to 12 ms, full sustain. Then distortion, OTT, and a cut of
the lows. Vibrato: slow, or a fast shiver.

**Flat organ.** Two sines and a square, a little hum, no movement, full sustain, short release. Played as short notes it is a chip arpeggio; the
note lengths do all the work.

And from FL's stock 3x Osc: saw, square an octave down, noise two octaves down with AM on. Enough for a lead.

## Making a layer set from one roll

Copy one roll to three sounds with **different jobs**, not three nice presets:

1. **Attack:** a pluck, short, a bit bright.
2. **Body:** saw or wavetable chords, wide, darker.
3. **Air:** the same an octave up, or a grainy copy, very quiet.

High-pass 2 and 3. Turn each off in turn: if nothing is missing, throw it out.

## Movement in the effects

- Comb filter or flanger, slow, then a step effect: a plain lead starts to talk.
- Step gate with falling ramps: every hold becomes a pulse.
- Distortion **before** the low-pass is round, after it is sharp.
- OTT at 20-40 % lifts the quiet tail of a pluck. At 100 % everything is a wall.

## Goes wrong

| Sign | Cause |
|---|---|
| smeared fast notes | release too long, reverb |
| toy | no dirt at all, one oscillator, no layer |
| buzzing that never stops | the noise is not under the same envelope |
| wide and hollow | many voices and no plain one in the middle |

## Check

`measure` the part alone: loudness, width, energy by band. Ask: "Is it the notes or the sound you like?" If it is the notes, stop turning knobs.

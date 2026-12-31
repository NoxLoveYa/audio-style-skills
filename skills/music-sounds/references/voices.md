# Voice as a sound

Not singing and not dialogue: a word or syllable used like an instrument. For spoken lines go to `audio-direction`.

**Whose voice?** The person's own, one they have leave to use, a voice made for the job, or a pack whose licence allows it. Not an artist's
or a creator's, also not rebuilt by a voice clone. Describe the treatment, not the person.

## Which treatment

| Heard as | Made by |
|---|---|
| baby voice, chipmunk | pitch up; formants too for the chipmunk |
| monster, slowed | pitch and formants down |
| robot, hard autotune | instant pitch correction, or a vocoder with a synth |
| old game console | sample rate cut to 5-11 kHz without a filter, 4-8 bits |
| phone, radio | band from about 300 to 3,400 Hz, some dirt |
| stutter | one word cut and repeated on the grid |
| chop as lead | one vowel on keys, each note cut short |
| ghost, pad | a vowel stretched long, reverb, no consonants |

**Pitch or formant?** Pitch is the note. Formants are the size of the head. Pitch alone up: the same person, singing high. Both up: a small
creature. A small formant shift goes a long way.

## High and crushed: the "game" voice

The voice at the start of one bright rage breakdown *measured*: around 436 Hz, mostly 360-550 (speech is about 100-220 Hz), sample rate cut
to about **6.5 kHz with no filter**, dry. The recipe below reached 432-434 Hz with the same mirror, on a system voice.

1. Say it high, smiling, near the microphone, a little too fast. **The take is half the sound.**
2. Pitch up until it sits near A4 (440 Hz): about +12 semitones on a high delivery, +14 on a usual female voice, up to +24 on a deep one.
   Formants only about +6, or all the way for a chipmunk.
3. Pitch correction, fast, in the key of the beat. Optional.
4. Cut under 180 Hz, compress hard.
5. **Sample rate reduction** to about 6.5 kHz, 8 bits, fully wet, the plugin's smoothing filter **off**. This is the step people miss: the
   mirrored copies above are the crunch. Turning down the treble instead only makes it dull.
6. No reverb.

With FFmpeg, 45710 / 7 = 6530 Hz:

```text
ffmpeg -i dry.wav -af "aresample=44100,rubberband=pitch=1.42:formant=shifted,rubberband=pitch=1.55:formant=preserved,highpass=f=180,acompressor=threshold=-22dB:ratio=5:attack=3:release=60:makeup=4,aresample=45710,acrusher=bits=8:samples=7:mix=1,aresample=44100" voice.wav
```

The two factors multiply: 1.42 moves voice and formants, 1.55 the voice alone; 1.6 and 2.5 for a deep voice. Another rate: change 45710 to
seven times it. It needs an FFmpeg with rubberband.

## A word as a drum

1. Record it once, short. Cut exactly at the first sound.
2. Place it on the grid: beats 1, 2, 3, then twice as fast on 4 and its "and", then the drop.
3. Same take each time. It is a drum now.
4. An 808 or a kick under each hit; fade each cut over 3-10 ms, or it clicks.

## A chop as a lead

One open vowel, tuned to C, into a sampler. Mono and glide on: it sings (`leads.md`). Formants up or down a little for a second voice.
Filter under 200 Hz.

## Goes wrong

| Sign | Cause |
|---|---|
| cheap robot | a synthetic take without expression; ask for a real one |
| only dull | a filter instead of a crusher |
| unintelligible | too many bits lost; words need their consonants, so mix in some dry over 3 kHz |
| clicks | cuts without fades |
| wrong key | the chop was not tuned |

## Check

`pitch` gives the note, `crush` the reduced rate. Ask: "What does it say?" and "How old is it?" The first answer should be right, the second
is the character.

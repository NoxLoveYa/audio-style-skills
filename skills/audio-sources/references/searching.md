# Searching without ears

Finding a file is not the same as knowing it fits. You narrow it down, a person hears it.

## From the wish to words

People who upload sounds name the **object, action, surface and place**, seldom the feeling. Translate:

| The wish | Search |
|---|---|
| a satisfying lid | "jar lid close", "wooden box lid", "tin box shut" |
| a premium click | "camera dial", "light switch soft", "pen click" |
| a sad robot | "servo slow", "motor stop", "power down" |
| cosy evening | "fireplace crackle", "crickets night", "rain window" |
| clay footsteps | "clay press", "putty", "leather glove tap", "bread dough" |
| creepy corridor | "ventilation hum", "metal pipe distant", "fluorescent buzz" |
| success | "marimba note", "glass ping", or make it |

- **Two or three plain English words** first. Then add one: material, "close", "single", "slow", "small", "loop".
- Try the thing that makes the same gesture: gloves for wings, dough for clay, a stapler for a small robot.
- Try the trade's words: *foley, one shot, room tone, ambience, impact, whoosh, creak, latch, rattle, handling*.
- Other languages on international sites: "porte", "puerta", "Tuer".
- Unwanted results share a word. Change the noun rather than adding more adjectives.
- Searches can be limited per day. Write the whole list first and start with what matters.

Filters: `--max 5` for single sounds, `--min 30` for beds. For anything sold, `--license cc0,by`. A length far from what you need says "a
different thing": a "click" of 40 seconds is a recording session, which may be exactly what you want for many takes.

## Reading a result

In order of weight:

1. **Licence** fits, or stop here.
2. **Description:** what was recorded, with what, where. A person who names a microphone and a distance usually cut with care.
3. **Title and tags** agree with each other.
4. **Length** fits the job.
5. **Comments, ratings, downloads:** people who heard it left these. "Nice creak, a bit of traffic" is worth more than a number. New
   sounds have none, and that says nothing against them.
6. **Same author, same series:** the next takes from the same room. Best way to a set that belongs together.
7. **Picture and measurements:** one onset or many, hum, clipped tops, a missing top end, speech.

Doubt is information. Pass it on: "Title says oak door, description is empty."

A weak match is a weak match. Say so, and offer the next step: other words, combine two, make it, record it, or leave it silent. Do not
present the best of a bad list as found.

## Candidates

- **Three** per place, each a different idea. More than five and people choose the first.
- Same loudness on the page.
- For the important ones one combination: this start, that body.
- Keep the rejected ones listed with the reason. It saves the next search.

## Small edits

With FFmpeg, always into a new file, then `add NEW --from ORIGINAL --changes "trimmed, mono"`. A sound layered from several recordings
gets one `--from` for each, so that every author stays in the credits.

| Edit | Command |
|---|---|
| cut 0.25 s from 0.30 s, short fade at the end | `ffmpeg -ss 0.30 -i in.wav -t 0.25 -af "afade=t=out:st=0.2:d=0.05" out.wav` |
| old console: mono, low sample rate | `ffmpeg -i in.wav -ac 1 -ar 11025 out.wav` |
| about 3 semitones lower, so larger and longer | `ffmpeg -i in.wav -af "aresample=44100,asetrate=44100*0.84,aresample=44100" out.wav` |
| 6 dB quieter | `ffmpeg -i in.wav -af "volume=-6dB" out.wav` |
| picture of the sound, to look at | `ffmpeg -i in.wav -lavfi showspectrumpic=s=1200x500 out.png` |

Pitch factor = 2 to the power of (semitones / 12). Take the cut points from the onsets that `measure` lists, a few milliseconds before
each. Layers, rooms and longer editing belong in an audio editor or the helpers.

## Recording it instead

Often the quickest way to something that belongs to nobody else, above all for handmade and product sounds. Give the person a list like
this:

- Phone on a folded towel, a hand's width away, aeroplane mode, soft furnishings around, fridge off.
- Ten seconds of the empty room first.
- Each gesture five to eight times, with a second of quiet between. Slow, normal, fast.
- Uncompressed if the phone offers it. Do not clean it up.
- Say the name of the object aloud before each group; it is cut out later.

Then `add` with their name as the author and the licence they decide.

## Previews

Preview files are for choosing. When the original needs an account, let the person fetch it, and replace the preview before shipping. The
licence is the same, the quality is not. Record the file that ships, not the preview.

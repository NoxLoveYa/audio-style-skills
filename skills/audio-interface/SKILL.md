---
name: audio-interface
description: "Sound for apps and websites: when no sound is the better answer, a small family of sounds with clear meaning, notifications, volume, haptics, browser autoplay rules, silent mode, and accessibility. Use when an app, site, dashboard, onboarding or web page should click, confirm, warn, notify or play music, or when someone asks whether it should make sound at all."
metadata:
  opencode/autoinvoke: false
  audio-style-skills: true
---

# Sound for apps and websites

Pointers, not rules. Load `clean-modern.md` of `audio-styles`, or the page of the product's own style.

## Is no sound better?

Often, yes. People work next to others, listen to music, or have a screen reader speaking. Ask of every sound:

1. **What does it tell** that the eye misses at that moment?
2. **How often** will one person hear it in a day?
3. **Who else** hears it?
4. **What if it is off?** Nothing may be lost.

| Good reasons | Weak reasons |
|---|---|
| something finished while they looked away | a button was pressed, on a page full of buttons |
| a call, a timer, a message they asked for | hover |
| recording started or stopped, payment done | page load, scrolling |
| eyes busy: camera, driving, exercise, cooking | "it feels empty" |
| games, music, children's and playful products | background music on a business site |

A sensible start: silent by default, or three to five sounds and a visible switch.

## A family, not a pile

Choose one material, one key, one room (usually none). Then vary only what carries meaning:

| Meaning | Habit |
|---|---|
| tap, toggle | shortest, quietest, hardly any pitch; off is on turned round |
| done | two notes or one with a small lift, soft end |
| warning | same instrument, lower or repeated; stands out through rhythm, not level |
| error | short, low, dry. Never mocking: people hear it at a bad moment |
| message | recognisable in one second, pleasant from another room |
| rare achievement | the only one that may be long |

Meanings of pitch are habits, not laws. Test: play them without names and ask which is which.

Do not use sounds that people already know as something else: phone rings, alarms, sirens, another product's signature.

## Make it belong

Apple's designers give three tests for sound and touch: it is plain what **caused** it; it **agrees** with what is seen and felt; it is
**useful**. In practice:

- Start with the visible response. Late is worse than none, so load short files in advance and trim their starts.
- Size, speed and weight match the thing that moves.
- With haptics: same moment, same character.
- For sounds that come often, small random changes in pitch and volume help; Apple's guidelines suggest this too.

## Volume

- Quieter than you first think; it plays next to somebody's music.
- All of the family within about 3 dB `(?)`, taps lowest.
- Do not take over the audio of other apps for an effect. Mix with it.
- Follow silent mode: on iPhone only sound that people clearly started should play there.
- A volume or off switch of your own, remembered.

## In the browser

- Browsers generally block sound until the person has clicked, tapped or typed on the page. Muted video may start alone. Plan for
  "blocked" as the normal case.
- With Web Audio, create or resume the `AudioContext` inside the first click.
- `decodeAudioData` needs the whole file. Short sounds: decode once, play many times. Long music: a media element, loaded when asked for.
- Mobile browsers differ in how silent mode treats a page. Test on a real phone.
- Offer an MP3 or AAC file for reach `(?)`; check current support tables when you choose others.
- Hero film: muted, looping, with a clear button for sound. Restart it from the beginning when they press it, or the story is half gone.

## Accessibility

- WCAG 1.4.2: sound that starts by itself and lasts over 3 seconds needs a way to pause, stop or turn it down, apart from the system
  volume. W3C's advice is not to start it at all.
- Never sound alone: pair it with text or a sign. In web pages mark status messages up so that screen readers announce them; keep your own
  sound clear of that speech.
- Videos with sound: captions, with the sounds that matter.
- No sudden loudness. Think of headphones and of people who are startled easily.
- "Reduce motion" says nothing about sound. Ask separately.

## Check

Measure: lengths, starts, loudness across the family, pitches against the key. Then in the real interface, on a phone, for a working day.

Ask: "Which one did you switch off?" "What do you think this means?" "Would you leave it on in a meeting?"

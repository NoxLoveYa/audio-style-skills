---
name: audio-game
description: "Sound for video games in any engine: turning events into a sound list, variations against repetition, footsteps and doors, loops and ambience, adaptive music, space, what stays audible when everything happens at once, loudness, accessibility and handing files to Godot, Unity, Unreal, Roblox or the web. Use when a game needs effects, ambience, music or an audio plan."
metadata:
  opencode/autoinvoke: false
  audio-style-skills: true
---

# Sound for games

Pointers, not rules. A game repeats, overlaps and waits, and the player causes it. Load one page of `audio-styles` for the sound.

## Start from events

List what the player **does**, what the world **answers**, and what they must **know**. One row each:

| Event | Tells the player | How often | Takes | Loop, 2D or 3D | Priority |
|---|---|---|---|---|---|
| step, wood | where I walk | 100 a minute | 4-6 | 3D mono | low |
| door opens | way is free | one a minute | 2 | 3D mono | middle |
| enemy sees me | danger, direction | rare | 2-3 | 3D mono | high |
| save | safe | rare | 1 | 2D | high |

Read the project for the events that exist already: animation markers, signals, collision, interface.

## Repetition

- The more often, the **shorter, softer and plainer**. Character belongs to rare sounds.
- Takes `(?)`: 4-6 for steps and hits, 2-3 for common actions, 1 for signals that must be recognised.
- **How different?** Steps and hits clearly: other contact, weight, length, so that `measure` shows it too. Interface and warning signals
  nearly the same on purpose, at most a touch of level `(?)`. Write it into the list, or someone "repairs" it.
- Never the same take twice in a row; small random changes, about a semitone and 1-2 dB `(?)`. Godot, Unity and Unreal have tools for it.
- Real takes beat pitch changes. One long recording of steps can be cut into many.

**Footsteps:** heel and toe in one file or two, start tight on the contact, triggered by the animation, not a timer. Change with surface
and speed. Sit low in the mix.

**Doors:** handle, movement, close as separate files, so that they follow the animation and can be interrupted. Locked needs its own clear
sound.

## Loops and ambience

- A bed without events, plus single sounds placed at random times and places. A bird inside the loop gives it away.
- Beds of a minute or more `(?)`; two of different length drift against each other.
- Test the join. MP3 encoders add padding at the ends, so use WAV or Ogg for loops unless your engine removes it.
- Fade between areas. Inside and outside differ in top and room, not only in level.

## Music that follows play

Simplest thing that works, in this order:

1. **Loop and silence.** Let music stop for minutes. It returns stronger.
2. **Two states**, calm and danger, with a fade or a change on the bar.
3. **Layers** of one piece, same tempo and length, added and removed.
4. **Short sections** chosen on the go. Untitled Goose Game cut two performances of each prelude into small pieces with ringing tails, and
   picks by what the goose does.

Decide what ends a state, so that music does not flip every few seconds.

## Space

- Sounds in the world: mono, positioned, with a distance at which they are gone. Interface, music, beds: stereo, not positioned.
- One reverb per room type. Do not bake a large room into files that will be placed in many.

## When all happens at once

1. Voice and danger. 2. The player's own actions. 3. Enemies near. 4. World. 5. Decoration.

- Limit how many of one kind may play at once; drop the oldest or farthest.
- Lower music and beds briefly for a signal, rather than making the signal louder.
- Give each important signal its own part of the spectrum and its own rhythm. In the same band at the same moment one hides the other;
  `audio-direction/references/match-check.md` measures that, and what a phone leaves: in one game set a boiler loop fell by 17 dB.

## Loudness

Sony's recommendation, as others report it: about -24 LUFS over a stretch of play for home consoles, -18 for portable, each within 2,
peaks at or below -1 dBTP `(?)`. Measure half an hour of real play, not the single files. Within a set, compare the files with each other.

## Everyone can play

Separate volumes for music, effects, voice and background; a mono option; a visible sign for each sound that matters. Xbox's accessibility
guidelines ask for these. Warn of sudden loud sounds.

## Hand over

- Names that sort: `step_wood_01.wav`, `door_metal_locked_01.wav`. A list of event, files, loop, volume, distance, random range.
- Short, frequent sounds as WAV; long ones and music as Ogg, or what the engine's manual says. No silence in front, it is heard as delay.
- Read the engine's limits first. Roblox, for example, takes files under 20 MB and 7 minutes.
- `CREDITS.md`, and the credits screen where a licence asks for it.

Then test **in play**, ten minutes, on speakers and headphones. Ask: "Which sound did you turn against?"

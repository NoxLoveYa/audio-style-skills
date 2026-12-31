# audio-style-skills

Agent skills about **sound and music with a direction**: what a style of sound is made of, where to find it, whether you may use it, and
how to notice when a result drifts away from what was asked.

They are for launch films, games, apps, websites and anything else that makes a sound, or should stay silent. They are the sibling of
[art-style-skills](https://github.com/NoxLoveYa/art-style-skills), which does the same for the look. Each side works without the other.

**Pointers, not rules.** The person's words and references come first, always. A style that is not listed gets its own half-page.

**An agent cannot hear.** It can read titles and descriptions, compare measurements and look at a spectrogram. It cannot know whether
something sounds good, and these skills tell it to say so. A person listens and decides.

## Skills

There are two entries. `audio-direction` is for sound as a whole, `music-direction` for music itself. Each reads the request, names the sound
and points to the one or two others that matter.

| Skill | Holds |
|---|---|
| `audio-direction` | reading a request, naming the sound, find / make / combine / leave silent, references, what every sound is made of, checking the match |
| `audio-styles` | nine pages: retro and chip, realistic foley, cartoon and handmade, horror, sci-fi, fantasy, cosy and lo-fi, cinematic trailer, clean modern |
| `audio-film` | launch films, trailers and video: spotting, silence, hits on the picture, the ending, loudness for the web |
| `audio-game` | events, variations, footsteps and doors, loops, adaptive music, priorities, files for the engine |
| `audio-interface` | apps and websites: when no sound is better, a small family, volume, browser rules, accessibility |
| `audio-music` | choosing or briefing music: tempo, instruments, form, edit points, loops, found or composed |
| `audio-sources` | sites, licences, credits, searching without ears, and the tool |
| `music-direction` | naming a style, what every piece is made of, taking a track or a tutorial apart without ears, ways to make music, checking the match |
| `music-sounds` | building the parts in any style: 808 and bass, leads that sing, chords and plucks, drums, pitched and crushed voices, chopping and reversing your own parts, what working synth patches share |
| `music-rage` | the first style family, counted over about 200 beat breakdowns: bright, dark and crowded rage, chord wall, cloud, UK underground, electro and dance rap, with drum and 808 grids |

Each style has one short page. For sound: touchstones, at a glance, material, envelope and space, pitch and music, silence, use, drift, check. For
music: touchstones, at a glance, **start here**, how it is built, a prompt, drift, use, check.

**Start here** is a table of recommendations for everything you did not decide: tempo, key, chords, drums, bass, sound. Say what you want
different and only that line changes, with what hangs on it, also when it leaves the style.

## Install

```powershell
git clone https://github.com/NoxLoveYa/audio-style-skills.git
cd audio-style-skills
./install.ps1                              # copy into ~/.config/opencode/skills (OpenCode)
./install.ps1 -Target ~/.claude/skills     # or Claude Code
./install.ps1 -Link                        # links instead of copies: a git pull updates them
./install.ps1 -Check                       # only check the files
./install.ps1 -Uninstall                   # remove them again
```

Copying the folders inside `skills/` by hand works just as well. The installer never replaces a skill of the same name that is not from
this repo.

### Make sure it loads

In OpenCode only `audio-direction` and `music-direction` show in the skill list. They name the other eight, which stay hidden
(`opencode/autoinvoke: false`) and cost no context until one is loaded. Tools that do not know this key list them all.

So everything depends on one of the two being loaded, and an agent that is busy with code may not notice that a volume setting or a
list of sounds to find is sound work. Its description says so, and a rule in your global `AGENTS.md` (OpenCode) or `CLAUDE.md` (Claude
Code) says it again in every session:

```markdown
- Before you make, choose or judge a sound (effects, ambience, voices, a mix), load the `audio-direction` skill; for music itself (a style, a
  beat, a track, one of its sounds) load `music-direction`. Then only the skills they name. This also holds when the sound is a small part of a
  coding task. A pure repair or a small edit to an approved sound does not need it.
```

## The tool

`skills/audio-sources/scripts/audio.py` needs Python 3.10 or newer and nothing else, plus FFmpeg for measuring. Run it from your project
folder with the full path to the script.

```text
audio.py search "wooden door creak" --max 5       find sounds: title, author, licence, length, source page
audio.py fetch ID_OR_RESULT --into sounds/door    download one and record where it came from
audio.py add FILE --title ... --license ...       record a file you got by hand, or one you edited
audio.py measure sounds/door/*.wav                length, loudness, peak, silence, onsets, brightness
audio.py page sounds --out audition.html          one page to listen: keep / change / drop, notes, copy the feedback
audio.py credits sounds                           write CREDITS.md; fails when a file has no record
```

It searches Openverse without an account, the Internet Archive, and Freesound with your own free key. A licence shown by a search can be
wrong: the source page decides. No sound files are in this repo.

## Taking music apart

`skills/music-direction/scripts/dissect.py` helps an agent read a song or a producer's video it cannot hear: a contact sheet, sharp frames,
tempo, key, energy by band, hits, the line of one voice and how it slides, and whether a sound was crushed. Python 3.10 or newer with numpy,
plus FFmpeg. It works on local files, never goes online, and its numbers are estimates that say so. How to use it:
[taking-a-track-apart.md](skills/music-direction/references/taking-a-track-apart.md).

## Choosing how to generate audio

The first time you request new audio without naming a method, the agent asks which to use for this project:

- **Codex Sound** uses your signed-in Codex CLI and OpenAI's Sound plugin for voice lines, effects, ambience and instrumental music.
  It sends the brief online and uses your plan.
- **Local tools** include [sfx-skill](https://github.com/owoevan-dev/sfx-skill) for editable effects and wordless voices
  and [music-skill](https://github.com/owoevan-dev/music-skill) for editable scores. Spoken dialogue needs a separate voice source.
- **Ask each time** leaves the choice to you on each new job.

"Use Codex for this line" works once. "Use local tools by default for this project" sticks. The agent stores the choice
in local Git config (`audio.route`) or `.audio-route` for a folder outside Git.
See [generation and setup](skills/audio-direction/references/generation.md).

## Numbers and sources

Numbers marked `(?)`, "about" and "a habit" are habits of the trade or guesses, for orientation only. The others come from the pages in
`SOURCES.md`. Site terms were read on 25 December 2026 and change; read them again before you ship. What is said about licences is
practical care, not legal advice.

Names of games, films and products describe sounds; nothing from them is included here.

## Changing or adding a style

- One page per style, at most 8 KB; a `SKILL.md` at most 5 KB. Same headings as its neighbours.
- Say what it is made of, what to search for and what to leave out, what pulls it to a neighbour, what to measure and what to ask.
- Name the page in `skills/audio-styles/SKILL.md`, and add the words people use for it to the table in `audio-direction`.
- Generic first: what holds for all music goes into `music-direction`, a sound that several styles use into `music-sounds`, what a family
  shares into its `SKILL.md`. Only the rest belongs on a style page. What music-skill already explains is linked, not repeated.
- A style of music gets one page in its family's skill (`music-rage` is the pattern), with a **start here** table: choice, recommended, also
  fits. Say how many tracks it was read from. Its words go into the table of `music-direction`.
- Leave "must" and "never" to safety, rights and accessibility.
- Say when a number is a guess. Open the page behind a fact and add it to `SOURCES.md`.
- Run `./install.ps1 -Check`.

## Built with and thanks to

`install.ps1` is adapted from art-style-skills, by the same author. Apart from that, no text, code or sound was copied from any of these.

| Project | What we took from it | Its licence |
|---|---|---|
| [art-style-skills](https://github.com/NoxLoveYa/art-style-skills) | the philosophy, the shape of the pages, the installer | MIT |
| [sfx-skill](https://github.com/owoevan-dev/sfx-skill) by owoevan-dev | optional helper for making effects; the idea of a listening page with keep / change / drop | MIT |
| [music-skill](https://github.com/owoevan-dev/music-skill) by owoevan-dev | optional helper for making music; the same idea | MIT |
| [vibe-motion/sound](https://github.com/vibe-motion/sound) | the idea to use what people who did hear a sound left behind: downloads, ratings, descriptions | none stated, so the idea only |
| [sfxmint-mcp](https://github.com/sfxmint/sfxmint-mcp) | the idea that finding a file is not the same as accepting it by ear, and that its origin belongs beside it | CC0 |
| [sfx-finder](https://github.com/thedomid/sfx-finder) by thedomid | the idea to look in your own library first, and to be honest about a weak match | MIT |
| [freesound-skill](https://github.com/MaksPyn/freesound-skill) by MaksPyn | the reminder that the terms of an API and the licence of a sound are two things | MIT |

The tool runs [FFmpeg](https://ffmpeg.org) (LGPL 2.1 or later, some parts GPL), which you install yourself. The two helpers stand on more
good work: FSD50K, VCSL and VSCO 2 Community Edition by Versilian Studios, MuseScore's MS Basic, FluidSynth. `SOURCES.md` has their links
and licences.

Text and code: MIT, see `LICENSE`.

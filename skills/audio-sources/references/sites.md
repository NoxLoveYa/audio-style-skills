# Sites

Read on 25 December 2026 unless marked "not checked". Terms change: open the page again before you ship. A site's licence and the licence
of one file on it are two things.

**Before you open a site's pages, read its `/robots.txt`** and respect it, also when a page would load. It names the bots and the paths that
are closed to them; look for your own name as well as for `*`. Where you are shut out, use the official API under its terms or a record
elsewhere, such as Openverse's, and give the person the links to open. Until they have looked, write "licence as recorded by Openverse,
not confirmed".

## Search by sound

| Site | Good for | Know this |
|---|---|---|
| **Openverse** (https://openverse.org) | first search for effects and music under open licences; no account | It gathers from other sites, Freesound and Jamendo among them, and does not verify licences: the original page decides, opened by you or by the person. Without an account it allows few searches a day (10 by its reply headers), so plan the wording. Freesound items arrive as MP3 previews, not originals |
| **Freesound** (https://freesound.org) | field recordings, foley, rooms, odd things | Each sound is CC0, CC BY or CC BY-NC; some old ones carry Sampling+, which bars advertising. The API's terms are separate: commercial use of the **API** is agreed with the university that runs it. Its robots file closes search, browsing and the API paths among others to all bots, and the **whole site** to some by name, ClaudeBot and GPTBot among them. An agent this covers opens no page there: it uses the API with the person's key and under its terms, or Openverse's record, and the person opens the links |
| **Internet Archive** (https://archive.org) | old recordings, radio, live music, noises | The uploader sets the licence field and it can be wrong. Much is there without a right to reuse it |
| **sfxmint** (https://sfxmint.com) | short effects for apps and games | The public library is CC0 by its own statement, with 3 free downloads a day. Sounds made to order there have another licence and come from AI: tell the person, some projects do not want that |

## Packs, a set from one hand

| Site | Good for | Know this |
|---|---|---|
| **Kenney** (https://kenney.nl/assets/category:Audio) | interface, impact, sci-fi, casino, jingles | CC0. Widely used, so players may know them |
| **Sonniss GameAudioGDC** (https://sonniss.com/gameaudiogdc) | professional recordings, very large ZIPs | Commercial projects, no credit needed. Not to be passed on as sounds, changed or not, nor inside a template or asset pack: keep the files out of public repositories. No use for training AI. The licence of the day you downloaded counts, so note the date |
| **OpenGameArt** (https://opengameart.org) | game effects and music | Licence differs per item: CC0, CC BY, CC BY-SA, GPL and others. Read each |

## Music

| Site | Good for | Know this |
|---|---|---|
| **Incompetech** (https://incompetech.com) | many moods, one composer | free with credit, or a paid licence without. Very widely used |
| **Free Music Archive** (https://freemusicarchive.org) | independent artists | The artist picks the licence; the site cannot give you another. Many are NC or ND, which rules out a product film |
| **Jamendo** (https://www.jamendo.com) | songs, bands | CC licences per track; commercial licences are sold separately. The API is free for non-commercial use only |
| **YouTube Audio Library** (in YouTube Studio) | music and effects for YouTube videos | Some tracks need credit. For use outside YouTube, read the track's licence first |
| **ccMixter**, **Musopen** | remixes; classical recordings | not checked |

## Limits to know

- **BBC Sound Effects** (https://sound-effects.bbcrewind.co.uk): free for personal, educational and research use. A product, game or
  launch film needs their paid licence.
- **Pixabay** (https://pixabay.com): its content licence allows use without credit, not resale of the bare file and not use as a
  trademark. So no sound logo from there. The API offers no audio and scraping is not allowed: a person downloads by hand.
- **ZapSplat**: automated access is forbidden. By hand, under its own terms.
- **Mixkit** (https://mixkit.co/license/): separate licences for music, effects and other items; read the one that applies.
- **Paid libraries and subscriptions** (Epidemic Sound, Artlist, A Sound Effect, Splice and others; not checked): look for advertising,
  games and apps, number of projects, what happens when the subscription ends, and who holds the licence, you or your client.
- **AI music and sound services** (not checked): read who owns the result, whether commercial use depends on the plan, and what the shop
  or platform says. Tell the person that it was generated.

## Making it

- OpenAI Sound via the Codex CLI can generate speech, effects, ambience and instrumental music. Check access and the
  project choice in `audio-direction/references/generation.md`.
- `sound-effects` (https://github.com/owoevan-dev/sfx-skill) and `music-production` (https://github.com/owoevan-dev/music-skill), both MIT
  and optional.
- Instruments to play with: VCSL (https://github.com/sgossner/VCSL) and VSCO 2 Community Edition (https://github.com/sgossner/VSCO-2-CE),
  both CC0.

## Not a source

Video sites, streaming services, films, other people's games, "free download" blogs, sound boards of famous clips, ringtones. Whatever the
title promises, the person who uploaded it rarely owned it.

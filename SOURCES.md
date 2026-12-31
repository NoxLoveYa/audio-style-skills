# Sources

Facts, dates and numbers come from the pages below, opened on 25 December 2026 unless a line says otherwise; the wording is ours. Everything not listed is common craft
knowledge or a guess, and numbers of that kind carry `(?)`, "about" or "a habit". Numbers that begin with "in one film" or "in one game set"
come from our own first two uses, one case each. No sounds, texts or code from these sources are in this repo, except
`install.ps1`, which is adapted from art-style-skills (same author, MIT).

## Tools we point to

Optional, not included, installed by you.

| Project | Used for | Licence |
|---|---|---|
| [OpenAI Sound](https://help.openai.com/en/articles/20001764-generating-sound-in-chatgpt-and-codex) | scripted speech, effects, ambience and instrumental music via Codex (checked 26 December 2026) | OpenAI service terms |
| sfx-skill, owoevan-dev: https://github.com/owoevan-dev/sfx-skill | making sound effects | MIT |
| music-skill, owoevan-dev: https://github.com/owoevan-dev/music-skill | making instrumental music | MIT |
| art-style-skills: https://github.com/NoxLoveYa/art-style-skills | the look that belongs to the sound | MIT |
| FFmpeg: https://ffmpeg.org/legal.html | measuring and small edits | LGPL 2.1 or later, GPL with some optional parts |

Data and tools behind the two helpers; we use none of them ourselves:

| Project | Licence |
|---|---|
| FSD50K, Fonseca and others, Universitat Pompeu Fabra: https://zenodo.org/records/4060432 | the collection CC BY; every clip has its own: CC0, CC BY, CC BY-NC or Sampling+. For commercial use its authors ask to be contacted |
| VCSL, Versilian Studios: https://github.com/sgossner/VCSL | CC0 |
| VSCO 2 Community Edition, Versilian Studios: https://github.com/sgossner/VSCO-2-CE | CC0 |
| MS Basic, MuseScore: https://github.com/musescore/MuseScore/tree/main/share/sound | MIT, by the licence file beside it, with its notices |
| FluidSynth: https://github.com/FluidSynth/fluidsynth | LGPL 2.1 |

## Ideas we learned from

| Project | Idea | Licence |
|---|---|---|
| art-style-skills: https://github.com/NoxLoveYa/art-style-skills | pointers instead of rules, name it in one line, drift, the half-page for an unlisted style | MIT |
| sfx-skill and music-skill, links above | a listening page with keep / change / drop | MIT |
| vibe-motion/sound: https://github.com/vibe-motion/sound | lean on what people who heard a sound left behind | none stated: idea only |
| sfxmint-mcp: https://github.com/sfxmint/sfxmint-mcp | finding is not accepting by ear; origin kept beside the file | CC0 |
| sfx-finder, thedomid: https://github.com/thedomid/sfx-finder | own library first, then the web; honest about weak matches | MIT |
| freesound-skill, MaksPyn: https://github.com/MaksPyn/freesound-skill | API terms and a sound's licence are two things | MIT |

## Craft and style

| Used in | Source | What for |
|---|---|---|
| `audio-direction` | Walter Murch on Transom: https://transom.org/2005/walter-murch/ | two and a half of a kind, about five layers in about five seconds, steps of one, two and three people |
| `audio-direction`, `audio-film` | Wikipedia, Audio-to-video synchronization: https://en.wikipedia.org/wiki/Audio-to-video_synchronization (CC BY-SA 4.0), quoting ITU-R BT.1359-1 | 45 ms early, 125 ms late. We could not read the figures in the ITU paper itself. The same page names stricter advice for television: 15 ms early, 45 ms late |
| `audio-direction` | Wikipedia, Foley: https://en.wikipedia.org/wiki/Foley_(sound_design) (CC BY-SA 4.0) | gloves for wings, padded coconut shells for hooves |
| `audio-styles`: handmade, foley | A Sound Effect, Adrian Rhodes on Early Man: https://www.asoundeffect.com/early-man-sound/ | weight of the figures, bare feet, little cloth |
| `audio-styles`: handmade | Den of Geek, Richard Starzak and Mark Burton on Shaun the Sheep: https://www.denofgeek.com/movies/richard-starzak-mark-burton-interview-shaun-the-sheep/ | voices: say the line, then do it without the words; the exhale |
| `audio-styles`: handmade | Movie Mom, Richard Starzak: https://moviemom.com/interview-shaun-the-sheep-co-director-richard-starzak/ | storyboards with a temporary track of grunts and squeaks, then the voice artist, then refining |
| `audio-direction`, `audio-game` | Wikipedia, Auditory masking: https://en.wikipedia.org/wiki/Auditory_masking (CC BY-SA 4.0) | the same band hides most; loud low sounds reach upwards |
| `audio-direction`, `audio-film` | Klippel, application note 24: https://www.klippel.de/fileadmin/klippel/Files/Know_How/Application_Notes/AN_24_Telecomm_Driver.pdf | micro-speakers: resonance between 200 Hz and 4 kHz, typically about 800 Hz, 12 dB per octave less below it |
| `audio-film` | Wikipedia, 24p: https://en.wikipedia.org/wiki/24p (CC BY-SA 4.0) | 24 frames a second as film rate; in video often 23.976 |
| `audio-styles`: handmade | Wikipedia, Mickey Mousing: https://en.wikipedia.org/wiki/Mickey_Mousing (CC BY-SA 4.0) | the term |
| `audio-styles`: horror | Akira Yamaoka, 2002: https://www.silenthillmemories.net/creators/interviews/2002.07.16_yamaoka_spelmusik_en.htm | why industrial, cold and rusty |
| `audio-styles`: horror | Akira Yamaoka, Game Developer: https://www.gamedeveloper.com/business/heaven-s-night-an-interview-with-akira-yamaoka | two states of music |
| `audio-styles`: horror | Wikipedia, Shepard tone: https://en.wikipedia.org/wiki/Shepard_tone (CC BY-SA 4.0) | its use in Dunkirk |
| `audio-styles`: retro | GamesRadar / Retro Gamer, the making of Resident Evil: https://www.gamesradar.com/making-of-resident-evil-shinji-mikami-interview | the door scene |
| `audio-styles`: retro | NESdev: https://www.nesdev.org/wiki/APU | NES channels |
| `audio-styles`: retro | Pan Docs: https://gbdev.io/pandocs/Audio.html | Game Boy channels |
| `audio-styles`: retro | Wikipedia, SID: https://en.wikipedia.org/wiki/MOS_Technology_6581 and YM2612: https://en.wikipedia.org/wiki/Yamaha_YM2612 (CC BY-SA 4.0) | Commodore 64 and Mega Drive voices |
| `audio-styles`: retro | SNESdev: https://snes.nesdev.org/wiki/S-SMP and fullsnes: https://problemkaputt.de/fullsnes.htm | SNES memory, voices, rate, echo |
| `audio-styles`: retro | psx-spx: https://psx-spx.consoledev.net/soundprocessingunitspu/ | PS1 voices, memory, rate, reverb, ADPCM as the only sample format. The seconds of sample time are our arithmetic from the block sizes |
| `audio-styles`: sci-fi | Wikipedia, Ben Burtt: https://en.wikipedia.org/wiki/Ben_Burtt (CC BY-SA 4.0) | lightsaber and blaster |
| `audio-styles`: trailer | Wikipedia, Braaam: https://en.wikipedia.org/wiki/BRAAAM (CC BY-SA 4.0) | the sound, its time, the disputed origin |
| `audio-styles`: cosy | ModeAudio, lo-fi hip-hop essentials: https://modeaudio.com/magazine/lofi-hip-hop-5-production-essentials | 60-80 beats a minute, filter around 2 kHz, one guide's view |
| `audio-styles`: cosy | Wikipedia, Lo-fi music: https://en.wikipedia.org/wiki/Lo-fi_music (CC BY-SA 4.0) | hiss, uneven playing, room noise |
| `audio-game` | Game Developer, the score of Untitled Goose Game: https://www.gamedeveloper.com/audio/getting-goosey-with-debussy-creating-an-adaptive-score-for-i-untitled-goose-game-i- | short sections, two performances |
| `music-rage`, `music-sounds` | a breakdown of one beat, BENJAMIN!, December 2026: https://www.tiktok.com/@iambenjam1n/video/7722881170572184863 | the parts, notes seen in its piano rolls, our measurements of its sound and voice |
| `music-rage`, `music-sounds` | the whole channel of BENJAMIN!, March 2025 to December 2026, 211 videos: https://www.tiktok.com/@iambenjam1n | all looked at, about 200 are breakdowns, over 100 read closely: notes, drum tracks, presets and effects on screen, tempo and levels measured by us. Counts, patterns and methods, no melodies |
| `music-sounds`: resampling | the same, How To Sample Any Video, October 2026: https://www.tiktok.com/@iambenjam1n/video/7696540615890193695 | the steps and settings |
| `music-sounds`: resampling | imagiro: https://imagi.ro/product/autochroma , Ouaricon: https://oaudio.io/products/ouaricon-grain-scatter , Little Fish Audio: https://www.littlefishaudio.co.uk/unracked/granular-1 , read 31 December 2026 | prices and what the free ones do; none tried |
| `music-rage`: UK underground | Wikipedia, UK underground rap: https://en.wikipedia.org/wiki/UK_underground_rap (CC BY-SA 4.0), read 31 December 2026 | what the scene mixes, who belongs to it |
| `music-sounds`: bass | FL Studio manual, Piano roll: https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll.htm and Fruity Limiter: https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/Fruity%20Limiter.htm , read 31 December 2026 | slide notes only in FL's own instruments; sidechain steps |
| `music-sounds`: bass | how to make 808s, ishi, November 2026: https://www.tiktok.com/@ishiomg/video/7703249305393564941 | layers, settings on screen, recording it twice; levels measured by us |
| `music-sounds`: leads | how to make your leads sing, ishi, November 2026: https://www.tiktok.com/@ishiomg/video/7708443598466911502 | settings on screen, vibrato by hand; slides and tempo measured by us |
| `music-rage` | Wikipedia, Prettifun: https://en.wikipedia.org/wiki/Prettifun , Rage: https://en.wikipedia.org/wiki/Rage_(music_genre) , Plugg: https://en.wikipedia.org/wiki/Plugg_(music) , Jerk: https://en.wikipedia.org/wiki/Jerk_(music_genre) , Hyperpop: https://en.wikipedia.org/wiki/Hyperpop , Digicore: https://en.wikipedia.org/wiki/Digicore (CC BY-SA 4.0), read 31 December 2026 | how the styles are described |
| `music-rage` | The Fader, August 2025: https://www.thefader.com/2025/08/04/prettifun-funhouse-deluxe-interview and Pitchfork, November 2024: https://pitchfork.com/reviews/albums/prettifun-funhouse/ | the quoted wish for bright, wide beats; chiptune, wall of sound, baby voice |
| `music-sounds`: bass | Wikipedia, Roland TR-808: https://en.wikipedia.org/wiki/Roland_TR-808 (CC BY-SA 4.0) | the machine and its year |
| `music-sounds` | KVR, Krush: https://www.kvraudio.com/product/krush-by-tritik | free, with sample rate reduction |
| `audio-interface` | Apple, Designing Audio-Haptic Experiences, WWDC19: https://developer.apple.com/videos/play/wwdc2019/810/ | cause, harmony, use |

## Loudness, platforms and engines

| Used in | Source | What for |
|---|---|---|
| `audio-music` | Spotify: https://support.spotify.com/us/artists/article/loudness-normalization/ | -14 LUFS, true peak -1 and -2 |
| `audio-film` | MeterPlugs: https://www.meterplugs.com/blog/2019/09/18/youtube-changes-loudness-reference-to-14-lufs.html and Production Advice: https://productionadvice.co.uk/stats-for-nerds/ | YouTube's -14 LUFS, only turned down. Measured by third parties; we found no figure from YouTube |
| `audio-film` | Torcoli and others, Preferred levels for background ducking, Journal of the AES 67 (12), 2019, abstract: https://cris.fau.de/publications/234640600/ | music at least 10 LU, ambience at least 15 LU below a commentary; 22 listeners with normal hearing, tastes differed a lot, non-experts wanted 4 LU more than experts |
| `audio-film` | Wikipedia, EBU R 128: https://en.wikipedia.org/wiki/EBU_R_128 (CC BY-SA 4.0) | -23 LUFS for television |
| `audio-game` | Flux, loudness presets: https://doc.flux.audio/mira/Metering_Loudness.html | Sony's -24 and -18 LUFS, each within 2. Sony's own page was not opened; the -1 dBTP limit was seen in search results only |
| `audio-film` | Apple, app previews: https://developer.apple.com/app-store/app-previews/ | 30 seconds, muted at first |
| `audio-interface` | MDN, autoplay: https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay ; Chrome: https://developer.chrome.com/blog/autoplay ; WebKit: https://webkit.org/blog/6784/new-video-policies-for-ios/ | when a page may make sound |
| `audio-interface` | MDN, decodeAudioData: https://developer.mozilla.org/en-US/docs/Web/API/BaseAudioContext/decodeAudioData | whole files only |
| `audio-interface` | Apple, Human Interface Guidelines, playing audio: https://developer.apple.com/design/human-interface-guidelines/playing-audio | silent mode, varying repeated sounds |
| `audio-game`, `audio-music` | web.dev, seamless playback: https://web.dev/articles/mse-seamless-playback | padding in MP3 |
| `audio-interface`, `audio-film` | W3C, WCAG 2.2: https://www.w3.org/WAI/WCAG22/Understanding/audio-control.html , https://www.w3.org/WAI/WCAG22/Understanding/low-or-no-background-audio.html , https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html , https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html | 3 seconds, captions, status messages. The 20 dB (1.4.7, level AAA) are for recorded **audio without a picture** that is mainly speech, not for films |
| `audio-game` | Xbox Accessibility Guidelines: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/105 and https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103 | separate volumes, mono, more than one sense |
| `audio-game` | Godot: https://docs.godotengine.org/en/stable/classes/class_audiostreamrandomizer.html and https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html | random takes, WAV and Ogg |
| `audio-game` | Unity: https://docs.unity3d.com/6000.0/Documentation/Manual/AudioRandomContainer.html and Unreal: https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-in-unreal-engine-5 | tools for random takes |
| `audio-game` | Roblox: https://create.roblox.com/docs/audio/assets | file limits |

## Sites, terms and licences

| Used in | Source | What for |
|---|---|---|
| `audio-sources` | Creative Commons FAQ: https://creativecommons.org/faq/ ; BY-ND 4.0: https://creativecommons.org/licenses/by-nd/4.0/legalcode.en | music with moving pictures is an adaptation |
| `audio-sources` | CC BY 4.0: https://creativecommons.org/licenses/by/4.0/deed.en ; CC0: https://creativecommons.org/publicdomain/zero/1.0/deed.en ; attribution: https://wiki.creativecommons.org/wiki/Recommended_practices_for_attribution | duties, limits, title / author / source / licence |
| `audio-sources` | Openverse terms: https://docs.openverse.org/terms_of_service.html | licences are not verified. The daily limits come from the headers of its API replies |
| `audio-sources` | Freesound: https://freesound.org/help/faq/ , https://freesound.org/help/tos_api/ , https://freesound.org/robots.txt | licences of the sounds, terms of the API. The robots file closes search, browsing, API and other paths to all bots, and the whole site to GPTBot, ClaudeBot, DotBot and Applebot |
| `audio-sources` | Sonniss licence 2.0 of 27 August 2026: https://sonniss.com/gdc-bundle-license/ | commercial use, no passing on, no AI training |
| `audio-sources` | Kenney: https://kenney.nl/support | CC0 |
| `audio-sources` | sfxmint: https://sfxmint.com/license | CC0 library, daily downloads, sounds made to order |
| `audio-sources` | BBC Sound Effects: https://sound-effects.bbcrewind.co.uk/licensing | personal, educational and research use |
| `audio-sources` | Pixabay: https://pixabay.com/service/license-summary/ | no resale alone, no trademarks |
| `audio-sources` | Mixkit: https://mixkit.co/license/ | one licence per kind of item; the texts themselves were not read |
| `audio-sources` | OpenGameArt: https://opengameart.org/content/faq | several licences |
| `audio-sources` | Incompetech: https://incompetech.com/music/royalty-free/licenses/ | credit, or a paid licence |
| `audio-sources` | Free Music Archive: https://freemusicarchive.org/License_Guide | the artist sets the licence |
| `audio-sources` | Jamendo API: https://devportal.jamendo.com/api_terms_of_use | API free for non-commercial use |
| `audio-sources` | YouTube Help: https://support.google.com/youtube/answer/3376882?hl=en and https://support.google.com/youtube/answer/6013276?hl=en | Audio Library credit; what a claim can do |

## Not confirmed

Left out of the pages, or marked there:

- How much bass a given phone loses. 800 Hz is typical for speakers of that size; the 400 Hz in our check is our own, milder choice.
- When a sound counts as covered by another, how different takes should be, and how well the clay and voice ideas
  carry over: one owner approved one finished film with them, and nobody compared them with other ways.
- A published loudness target for TikTok, Instagram or X.
- The terms of ccMixter, Musopen, paid libraries and AI services: "not checked" in `sites.md`.
- ZapSplat's page did not open for us; that it forbids automated access was read earlier by someone else on this project.
- The rage pages: nearly everything counted comes from one producer, who also sells the sound kits seen. Their habits and the styles cannot be told apart
  here. Bleood, Waera, Lucy Bedroque, Yeat, UK underground and electro rap rest on one to four beats each. The Start here tables are our choice from what was common there. Small text on screen may be misread.
- The music pages: two more videos were taken apart, for the 808 and the lead. Settings are theirs, everything marked as a
  starting value is ours, and nobody has yet judged by ear a track made from these pages. The crushed voice was rebuilt on two system voices and
  agreed in pitch and rate; how it sounds was not judged.
- The search words on the style pages were chosen by experience. They were not tested against a site.

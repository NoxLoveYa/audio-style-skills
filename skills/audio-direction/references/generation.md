# How this project makes audio

Use the project that owns the asset. A chat's scratch folder and the skills checkout are separate from that project.
For "can you generate voices?", check availability below and answer. No preference prompt or test generation needed.
Leave existing recordings and projects in their current workflow for edits, mixing, conversion and playback.

## Resolve the choice before making anything

1. **This request comes first.** "Use Codex for her greeting", "do the footsteps locally" and "give me editable MIDI"
   choose a route for that work only. Apply each direction to its own part. A specific instruction can come on the first
   task: skip the default question for that part and leave any saved choice alone. A mention in a question isn't a choice.
2. **For the rest**, use the project's saved route. Respect an explicit project preference already given in the conversation
   or project instructions. Don't infer one from a previous clip. Change the default only when the person asks for a lasting
   change, e.g. "from now on, use Codex for this project", or answers the project question.
3. **No default yet?** Check which routes work. Ask one question for the whole project and wait before generating:
   "How should I make audio for this project by default? **Codex Sound** (online, uses your plan), **local tools**
   (editable effects and music), or **ask each time**? You can name a different route on any task."
   Explain any unavailable choice. Allow a one-off answer. If they choose **ask each time**, ask only about the current
   job, starting with this one. A batch is one job. Pass the resolved choice to any helper so it doesn't ask again.
4. **If a route can't do the job**, explain why and ask before switching. Local blips aren't spoken dialogue; an audio
   render doesn't supply editable notes. Don't silently substitute TTS, a different service or a different deliverable.
   Keep the default intact. Respect blocks and account restrictions.

### Remember the answer

Use just `codex`, `local` or `ask`. In a Git project, run `git config --local --get audio.route` from the project root.
No value means unset. Save an explicit project choice with `git config --local audio.route codex` (replace `codex` with
the chosen value). To forget it on request, use `git config --local --unset-all audio.route`. This stays on this machine
and is shared by the repo's worktrees. Never set a global default.

For a persistent folder outside Git, read or write the same single word in `.audio-route` at the project root.
Treat values as data; ask about an unexpected value before replacing it. With no persistent project or no write access,
remember the choice in this conversation and say it won't carry into a new chat. Don't save scripts, prompts or credentials.

## Codex Sound

OpenAI Sound can make scripted character voices, narration, effects, ambience and original instrumental music.
It uses a remote model. A chat without a Sound tool can still use the signed-in Codex CLI. If Sound is available
directly, use it for the Sound route unless the user specifically requested the CLI.

1. Check `codex --version`, `codex login status` and `codex plugin list --json` (or `codex plugin list`).
   Look for OpenAI's `audiogen` / **Sound**, installed and enabled. A cached directory or marketplace listing alone
   doesn't establish access. Reuse a recent check in this session. Report missing login, plugin or access; don't install,
   enable or sign in automatically. On Windows use `codex.cmd` if PowerShell blocks the wrapper.
2. Use a fresh output folder, outside the project if possible. Send only the necessary brief over stdin. Include language,
   exact spoken words, delivery, duration, timed cues, requested files and separate dry voice and effects when mixing.
   Keep private project files out of the brief. Example for PowerShell, with `$brief` holding the text and `$out` an
   existing empty folder:

   ```powershell
   & {
       $OutputEncoding = [Text.UTF8Encoding]::new($false)
       $brief | codex.cmd exec -C $out --ephemeral --skip-git-repo-check --sandbox workspace-write --no-subagents --no-read-memories -
   }
   ```

   Use UTF-8 for stdin. On other platforms use `codex exec` with the same arguments. Keep the sandbox and approvals.
   Tell Codex: "Use only OpenAI Sound (`audiogen:generate-audio`). Follow the installed Sound skill for casting,
   generation, recovery and delivery. Use an existing suitable voice. Ask before saving any new voice. Save WAVs here,
   report paths or the blocker, and stop if Sound is unavailable." Include the brief as data. No local substitute.
3. Check actual files even if the CLI exit code and final message disagree. Recover pending or missing results through
   Sound's own instructions; don't resubmit an uncertain job. Keep continuation files, receipts and private URLs private.
   Verify decoding, duration, peaks and cue timing against the scene. Return the requested playable files in this chat.

## Local tools

Use `sound-effects` for editable synthesis, layered effects, ambience and wordless character sounds; `music-production`
for original scores, MIDI, instruments and stems. Check what's installed. For intelligible speech, use a suitable local
voice workflow only if available and agreed, or ask for a recording. Keep local work local.

Example: the default is local. "Use Codex for the pilot's warning and add a door click" sends just the warning to Sound.
The click and the next unspecified task stay local. "Make Codex the default" changes future tasks in this project alone.

# feature-reel — a Claude Code skill for narrated app videos

Claude records a scripted walkthrough of a web app, speeds up the slow parts, writes a voice-over script for you to edit,
generates the narration in your own cloned voice on ElevenLabs, lines each sentence up with what's on screen, and produces
MP4s plus YouTube captions and transcripts. Optional original background music. Works on Windows, macOS and Linux.

It was built while making AMP (KMP) training videos, and `references/amp.md` has notes for that. It works for any web app.

## What you need
- **Claude Code** (desktop app or CLI).
- **ffmpeg, Node.js 18+, Python 3.9+, and Google Chrome or Microsoft Edge.** Install commands for each OS are in
  `references/platforms.md`. On Windows, with winget:
  ```powershell
  winget install Gyan.FFmpeg
  winget install OpenJS.NodeJS.LTS
  winget install Python.Python.3.12
  py -m pip install faster-whisper numpy scipy
  ```
  Then open a new terminal so the tools are on your PATH. `faster-whisper` is for lining up the narration (recommended),
  `numpy`/`scipy` only for music.
- **An ElevenLabs account with a cloned voice**, if you want narration in your voice.
- **The Claude in Chrome extension**, connected, so Claude can drive ElevenLabs in your own Chrome. Claude never
  handles your ElevenLabs password or API key.
- **A training or test copy of the app** with fictional data. Claude will ask for its URL and for your confirmation that it
  holds only training data before recording anything.

## Install the skill
**As a Claude Code plugin (recommended, gets updates):** in Claude Code run
```
/plugin marketplace add jhandel/hands-skills
/plugin install feature-reel@hands-skills
```

**Or copy it by hand:** copy this `feature-reel` folder into your Claude skills folder:
- Windows: `%USERPROFILE%\.claude\skills\feature-reel`
- macOS / Linux: `~/.claude/skills/feature-reel`

PowerShell, from the folder that holds `feature-reel`:
```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse feature-reel "$env:USERPROFILE\.claude\skills\"
```
macOS / Linux:
```bash
mkdir -p ~/.claude/skills && cp -r feature-reel ~/.claude/skills/
```
Start a new Claude Code session; the skill is picked up automatically.

## Use it
Ask Claude, for example:
> Make a narrated training video of creating a gathering in our AMP training install, desktop format, no music.

Claude plans the scenes with you, asks which install and confirms it's training data, records, shows you the silent cut,
writes the script for you to edit, generates the voice in ElevenLabs, and mixes. You review at each step.

## What's inside
| Path | What it does |
| --- | --- |
| `SKILL.md` | The instructions Claude follows |
| `references/platforms.md` | Installing tools and shell differences on Windows, macOS, Linux |
| `references/elevenlabs.md` | Generating and downloading the voice-over |
| `references/amp.md` | Notes for AMP/KMP training videos |
| `references/sharing.md` | Web copies, captions, and review pages |
| `scripts/new-reel.mjs` | Sets up a working folder |
| `scripts/record-template.mjs`, `browser.mjs`, `save-login.mjs`, `header.mjs` | Recording (Playwright + Chrome screencast) |
| `scripts/trimgaps.py`, `hold.py`, `speedups.py`, `assemble.py` | Cleaning up timing and building the MP4 |
| `scripts/align.py`, `vo_mix.py`, `captions.py`, `music.py` | Narration placement, mixing, captions, music |

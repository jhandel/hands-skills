# Feature Reel for OpenAI Codex and Claude Code

Record a phone or desktop walkthrough with Playwright. Review the silent edit and the script, then add narration in your chosen voice, optional music and synchronized captions. Export an MP4, an SRT file and a transcript. Pair each training lesson with an illustrated PDF guide. The workflow runs on Windows, macOS and Linux.

## Install

[Install from the Hands Skills marketplace](https://github.com/jhandel/hands-skills#hands-skills) for your client, or copy this entire folder to `~/.agents/skills/feature-reel` for Codex or `~/.claude/skills/feature-reel` for Claude Code. Start a new session.

1. Install Node.js 18+, Python 3.9+, FFmpeg with ffprobe, and Chrome, Edge or Playwright Chromium. The [platform guide](references/platforms.md) includes per-OS commands. The reel setup script installs Playwright in the working folder.
2. For automatic speech alignment, install `faster-whisper`. For optional background music, install `numpy` and `scipy`.
3. For generated narration, [connect ElevenLabs MCP](references/elevenlabs.md) using your client’s OAuth flow. Check that the correct workspace and voice are available. You can also use a supplied recording or skip narration.

## Make a walkthrough

> Make a narrated desktop training video of creating a gathering on my training install, without music.

Supply the exact training URL and confirm the site contains only fictional data that can be changed. Review the proposed scenes and silent cut before approving the spoken text. For paid narration, confirm the voice and number of takes. A single take is the default. The assistant saves the audio on the recording host, aligns it to the scenes and asks you to listen before sharing.

## Resources

| Path | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Recording, editing, narration and export workflow |
| [Platform setup](references/platforms.md) | Dependencies and cross-platform commands |
| [ElevenLabs MCP](references/elevenlabs.md) | Setup, remote authorization, generation and recovery |
| [AMP and KMP](references/amp.md) | Training site guidance |
| [Training lessons](references/training.md) | Lesson tracker, screenshot PDFs, handbook and reusable AMP video style |
| [Sharing](references/sharing.md) | Web copies and review pages |
| `scripts/new-reel.mjs` | Working folder setup |
| `scripts/record-template.mjs`, `browser.mjs`, `save-login.mjs`, `header.mjs` | Screen recording |
| `scripts/trimgaps.py`, `hold.py`, `speedups.py`, `assemble.py` | Timing and video editing |
| `scripts/save_take.py`, `align.py`, `vo_mix.py`, `captions.py`, `music.py` | Audio transfer, alignment, mixing and captions |

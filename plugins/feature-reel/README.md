# Feature Reel

Create narrated walkthroughs of web apps with **OpenAI Codex** or **Claude Code**. Both clients use the same Playwright recorder, editing scripts, ElevenLabs MCP workflow and caption tools. Training lessons include a [step-by-step PDF with screenshots](skills/feature-reel/references/training.md).

## Install

**OpenAI Codex** (terminal)

```sh
codex plugin marketplace add jhandel/hands-skills
codex plugin add feature-reel@hands-skills
```

**Claude Code** (in the chat)

```text
/plugin marketplace add jhandel/hands-skills
/plugin install feature-reel@hands-skills
```

Start a new session and [check the recording requirements](skills/feature-reel/README.md). For generated narration, [connect ElevenLabs over MCP](skills/feature-reel/references/elevenlabs.md). You can also supply your own audio or make a silent walkthrough.

Try asking “Make a two-minute desktop walkthrough of filing a report on my training site. Show me the silent cut and script before generating narration.”

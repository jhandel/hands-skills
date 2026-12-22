# hands-skills

Install skills for **OpenAI Codex** or **Claude Code** from the same GitHub repository. Each plugin has one shared set of instructions, scripts and references.

| Plugin | What it does |
| --- | --- |
| [Feature Reel](plugins/feature-reel/) | Record a web app walkthrough, review the script, add optional ElevenLabs narration and export an MP4, captions, transcript and illustrated training guide. |

## OpenAI Codex

Run these commands with a current Codex CLI on the machine that runs your sessions.

```sh
codex plugin marketplace add jhandel/hands-skills
codex plugin add feature-reel@hands-skills
```

Start a new session and select `feature-reel` from the skills menu. If you use the desktop app, restart it after adding the marketplace and look for **Hands Skills** in the Plugins directory. To refresh the catalog, run `codex plugin marketplace upgrade hands-skills`.

## Claude Code

Run these commands in Claude Code.

```text
/plugin marketplace add jhandel/hands-skills
/plugin install feature-reel@hands-skills
```

Start a new session and use `/feature-reel:feature-reel` or describe the walkthrough you want. To update, run `/plugin marketplace update hands-skills` followed by `/plugin update feature-reel@hands-skills`.

## Before your first recording

Follow the [Feature Reel setup guide](plugins/feature-reel/skills/feature-reel/README.md) for Playwright, FFmpeg and Python. Record on an install with fictional data that is safe to change.

**For generated narration**, [connect the hosted ElevenLabs MCP server](plugins/feature-reel/skills/feature-reel/references/elevenlabs.md) in your chosen client. The plugin installs independently of this optional connection. You can sign in on a different computer and download audio directly onto the recording host.

## Manual installation

To use a skill without its marketplace, clone this repository and copy the entire `plugins/<plugin>/skills/<skill>` directory, including scripts and references, into the user skills directory below. On Windows, replace `~` with your user profile directory.

| Client | Example destination |
| --- | --- |
| OpenAI Codex | `~/.agents/skills/feature-reel/` |
| Claude Code | `~/.claude/skills/feature-reel/` |

Start a new session. Use one installation method per client so the same skill does not appear twice. Manual copies need to be refreshed by hand.

## Adding a plugin

```text
.agents/plugins/marketplace.json          # Codex catalog
.claude-plugin/marketplace.json           # Claude Code catalog
plugins/<plugin>/
  .codex-plugin/plugin.json               # Codex manifest
  .claude-plugin/plugin.json              # Claude Code manifest
  skills/<skill>/
    SKILL.md                              # shared instructions
    references/                           # optional supporting docs
    scripts/                              # optional executable helpers
```

1. Keep one skill folder per workflow. Resolve resources relative to the loaded skill so the same files work in either plugin cache and in manual installs.
2. Point both catalog entries at the same `./plugins/<plugin>` directory. Match the name and version in both manifests and the Claude catalog. Bump the plugin version for updates.
3. Add a row above. Document dependencies and any sign-in or paid steps in the plugin folder.
4. Run `python3 -m unittest discover -s tests` for offline catalog and audio checks. Install FFmpeg to include the conversion test.
   For training exports, prepare a fresh workspace with `new-reel.mjs` and run `node tests/training.mjs /path/to/prepared-reel` with the [AMP render dependencies](plugins/feature-reel/skills/feature-reel/references/training.md#amp-training-layout).
5. Run `claude plugin validate .` and `claude plugin validate plugins/<plugin>`. In clean test profiles, add the local checkout with `codex plugin marketplace add .` and `claude plugin marketplace add "$PWD"`. Install the plugin from both catalogs and verify its bundled files before publishing.

See the [OpenAI plugin packaging guide](https://developers.openai.com/plugins/build/plugins) and [Claude Code marketplace guide](https://code.claude.com/docs/en/plugin-marketplaces).

## License

[MIT](LICENSE)

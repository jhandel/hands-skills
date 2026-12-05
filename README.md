# hands-skills

Shareable [Claude Code](https://claude.com/claude-code) skills by Josh Handel, packaged as a plugin marketplace so you
can install just the ones you want and get updates.

## Install

In Claude Code (CLI or desktop app):

```
/plugin marketplace add jhandel/hands-skills
```

Then install any skill below, e.g.:

```
/plugin install feature-reel@hands-skills
```

Or browse with `/plugin` → **Discover**. Update later with `/plugin marketplace update hands-skills`.

From a terminal instead:

```bash
claude plugin marketplace add jhandel/hands-skills
claude plugin install feature-reel@hands-skills
```

Prefer not to use plugins? Every skill is a plain folder under `plugins/<name>/skills/<name>/`: copy it into
`~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`) and start a new session.

## Skills

| Skill | What it does |
| --- | --- |
| [feature-reel](plugins/feature-reel/skills/feature-reel/) | Narrated screen-recording videos of a web app's features: scripted Playwright walkthrough, speed-ups, voice-over in your own ElevenLabs voice, optional music, YouTube captions. |

## Repo layout

```
.claude-plugin/marketplace.json          # lists every plugin in this repo
plugins/<name>/.claude-plugin/plugin.json
plugins/<name>/skills/<name>/SKILL.md    # the skill itself (+ scripts/, references/)
```

### Adding a new skill

1. Create `plugins/<name>/skills/<name>/SKILL.md` (plus any `scripts/` or `references/`).
2. Add `plugins/<name>/.claude-plugin/plugin.json` (copy an existing one).
3. Add an entry to `.claude-plugin/marketplace.json` and a row to the table above.
4. Run `claude plugin validate .` and push. Bump `version` when you change a skill so users get the update.

## License

[MIT](LICENSE)

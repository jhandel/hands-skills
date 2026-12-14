# ElevenLabs narration over MCP

Use the [hosted ElevenLabs MCP server](https://elevenlabs.io/docs/eleven-api/resources/mcp-server) for text to speech. The user authorizes a workspace through OAuth. The client runs where the reel is built, so a browser on another machine can handle sign-in. Audio downloads go straight to the reel folder.

Skip setup for silent videos, music-only videos or narration the user has already supplied. Generation spends the selected workspace’s credits. Connection and voice lookup do not generate speech.

## Connect once

Use a current client. If ElevenLabs is already available, verify the tools below before adding another connection. Use the workspace’s regional endpoint if it requires data residency. If the feature-reel plugin is installed, configure the server separately so silent projects do not require ElevenLabs. Leave credentials, callback URLs and signed media links out of chat, Git, terminal history and logs.

### OpenAI Codex

On the machine running Codex, merge the following table into the user’s `~/.codex/config.toml` (or `$CODEX_HOME/config.toml`). Edit an existing `elevenlabs` table in place if present. Keep unrelated settings.

```toml
[mcp_servers.elevenlabs]
url = "https://api.elevenlabs.io/v1/mcp"
scopes = ["text_to_speech", "flows"]
```

Run `codex mcp login elevenlabs`. Choose the workspace, review Text to Speech and Flows access, and authorize. Check `codex mcp list` and start a new session. The two scopes cover voice selection and the generation, status and retrieval calls used below.

**Remote or headless host.** With the same configuration, run this in the user’s own terminal on the recording host.

```sh
codex mcp login elevenlabs --no-browser --scopes text_to_speech,flows
```

Open the printed link in the user’s browser and sign in. A loopback callback page can fail to load on a separate computer. Copy the full redirect URL from the address bar and paste it only into the hidden prompt in the original terminal. The assistant should never receive the callback. See [Codex MCP authentication](https://developers.openai.com/codex/mcp).

### Claude Code

Run this in a terminal on the recording host to make the connection available across the user’s projects. Omit `--scope user` for a connection local to the current project.

```sh
claude mcp add --transport http --scope user elevenlabs https://api.elevenlabs.io/v1/mcp
```

In Claude Code, open `/mcp`, select `elevenlabs` and choose **Authenticate**. Follow the sign-in prompt, check the workspace and review the requested permissions. Confirm the server is connected in `/mcp`. See [Claude Code MCP setup](https://code.claude.com/docs/en/mcp).

## Verify without spending credits

1. Find `creative_list_voices`, `creative_generate_speech`, `creative_get_flow_run_status` and `creative_get_generations` in the client’s tool list. Names may have a server prefix. If missing, check the endpoint, workspace and permissions, then refresh the connection or start a new session. Keep the silent cut and script available if setup is blocked.
2. Ask which voice to use if unspecified. Call `creative_list_voices` with `search` set to the display name and `languages` set to the speech language, for example `["en"]`. Inspect additional pages when needed. Use the matching `voice_id`. Resolve absent or ambiguous matches with the user before spending credits. Never silently substitute a library voice for a saved voice.
3. Confirm the approved wording in `tts.txt`, one paragraph per scene. Spell out numbers, domains and acronyms for speech. Keep ordinary spelling in `display.txt` for viewers. Confirm the model and number of takes. The model choices are in the live tool schema. Use `estimate_only: true` for a cost preview when available.

## Generate once per approved script

- After the user approves generation, call `creative_generate_speech` with the complete `prompt` from `tts.txt`, the selected `voice_id` and `model_id`, and an explicit `generations_count`. Use **one** take unless more were requested. Omitting the count can generate two paid takes. Use a separate request for each approved chapter.
- Save the returned `flow_id`, `node_id` and `session_ids` in private project notes immediately, along with the voice, model and chapter. Reuse those IDs after an interruption. Keep signed links out of the notes.
- Poll `creative_get_flow_run_status` with the same `flow_id` and `session_ids`. Honor `poll_after_seconds`. Stop on `all_completed` or `has_failures`. If progress stalls, keep the IDs and report the pending state. A timeout or lost response is not permission to generate again. Check the existing Flow for a completed or pending generation first.
- Match each completed audio result to the request. Save its `id` as the generation ID and record any reported credit cost. On partial failure, keep completed takes and report which failed. Obtain approval before any additional paid attempt.

## Save and verify the take

Use the completed audio entry’s `content_url`. For an expired link, call `creative_get_generations` with `flow_id` and `generation_ids` and use the matching `full_res_url`. Refreshing the URL does not create new speech. If IDs were lost, `creative_get_flow` and `creative_get_flow_node` can recover them from the known flow.

Run [save_take.py](../scripts/save_take.py) on the recording host. It accepts a signed URL or the structured JSON response from either retrieval call on **standard input**. Pipe the value privately, or redirect from a temporary file readable only by the user. Keep that file outside the repository and delete it after use. Never put the signed URL in a command argument. Given multiple results, pass `--generation-id` with the selected audio ID. Use the JSON object with the `generations` array, without the client’s outer response envelope.

```sh
# Bash or zsh, from the reel folder. The file contains only the structured MCP result.
python3 save_take.py vo-take1.mp3 < "$private_result"
```

```powershell
Get-Content -Raw -Encoding UTF8 $private_result | py save_take.py vo-take1.mp3
```

For a series, use `out/<chapter>/vo-take1.mp3`. Name additional takes sequentially. The helper checks the HTTPS media host, validates the audio and preserves original MP3 bytes. It converts other audio formats with FFmpeg and refuses to replace an existing take. For an older reel, run the helper from the installed skill’s `scripts` folder.

Keep earlier rounds in a separate folder. Align and mix the selected take using steps 5–6 of [the skill](../SKILL.md). Recompute timings and captions when switching takes. Regenerate only chapters with approved changes. Report the saved paths, durations and known costs, then ask the user to listen.

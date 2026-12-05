# Voice-over on ElevenLabs, in the user's own voice

The user has an ElevenLabs account with a trained clone of their voice and is signed in to it in their Chrome. Work through
**Claude in Chrome**: load the `anthropic-skills:chrome-browser` skill and its tools first. Never ask for, type or log their
password or API key.

## Through the website (the usual way)
1. Open a new tab at `https://elevenlabs.io/app/speech-synthesis/text-to-speech`.
   - If it shows a sign-in page, ask the user to sign in there, then continue.
2. **Voice:** ask the user which voice is theirs (its name in the voice picker) and select it. **Model:** the newest
   expressive model offered, unless the user prefers another. Leave stability and similarity at their defaults.
3. **Text:**
   - Read what is already in the text box first. The user may have edited the script there; their version wins. Note any
     differences from `voiceover-script.md` and tell them.
   - The box can hold several speaker blocks. Make sure there is exactly one, set to the user's voice; remove any empty
     extra block.
   - Clear the text (hover the box and use its clear control), click into it, and type the TTS text: one paragraph per
     line, a blank line between lines.
   - Before generating, check with a small page script that the box holds one speaker block and the expected number of
     characters.
4. **Generate.** This spends the user's credits; one generation per script (or per chapter) is normal. Each generation
   gives **two takes**.
5. **Download both takes.**
   - The layout shifts after generating, so use `find` with "Download" and click the refs under the newest generation,
     not screen coordinates.
   - Files land in the user's Downloads folder as `ElevenLabs_<date>_<voice name>_….mp3` (see `platforms.md` for the
     folder on each OS). Move them into the reel folder as `vo-take1.mp3` and `vo-take2.mp3`; keep earlier rounds in
     `takes-v1/`, `takes-v2/`, …
   - If the filename shows a different voice name than expected, check the History panel to see which voice generated it,
     and tell the user to listen before using it.
6. Close the tab you opened.
7. Mix with take 1; mention take 2 so the user can pick by ear (`--vo vo-take2.mp3`, nothing else changes).

## A series of videos
- Generate one take per chapter, with that chapter's lines only. Name them `out/<chapter>/vo-take1.mp3` etc.
- After a feedback round, regenerate only the chapters whose lines changed, and run `align.py` on each new take.

## Through the API (only if the user sets it up)
Only if the user has put `ELEVENLABS_API_KEY` in their environment themselves; use it without printing it. The
`/v1/text-to-speech/<voice_id>/with-timestamps` endpoint returns `audio_base64` plus a character alignment, from which
exact line boundaries can be computed instead of running `align.py`. List voices with `GET /v1/voices` and models with
`GET /v1/models` (header `xi-api-key`). Build JSON bodies with a script, not by hand, so quotes in the text survive.

## Writing for the voice
- Spell things the way they should be said: domains ("example dot org"), numbers and prices ("six dollars"), acronyms
  ("R S V P", "A M P", "three D" if "3D" comes out wrong).
- Short sentences. Commas and full stops shape the pacing; a dash gives a slightly longer breath.
- One script line per paragraph, so every line boundary is a clear pause.

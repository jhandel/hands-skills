---
name: feature-reel
description: Create narrated or silent web app walkthroughs, training videos and product demos with Playwright. Edit pacing, generate approved voice-overs via ElevenLabs MCP, mix optional music and export MP4s, captions, transcripts and step-by-step PDF training guides with screenshots.
---

# Feature reel: scripted screen recording + voice-over (+ music) + captions

Ask the user to review each stage marked ★. Skip narration steps for a silent reel.

1. **Plan** ★ → 2. **Record** (Playwright drives the real app; the CDP screencast saves frames) → 3. **Assemble** (speed-ups, MP4) ★ → 4. **Script** ★ (the user edits it) → 5. **Voice** (ElevenLabs MCP or supplied audio) → 6. **Mix + captions** ★

Resolve `$S` to the `scripts` directory alongside this loaded `SKILL.md`. This works in the OpenAI Codex
and Claude Code plugin caches and in manual installations. Use `new-reel.mjs` to copy scripts to a working
folder before editing them.

**Platform:** everything here runs on Windows, macOS and Linux. Read `references/platforms.md` in step 0 when on Windows, or
when a command fails because of the shell, Python launcher or paths. Below, `python` means whichever of `python3`, `python`
or `py` works on this machine (find out in step 0 and use it consistently).

## 0. Requirements (check first, then tell the user what's missing)
- `ffmpeg` and `ffprobe` on PATH, Node.js ≥ 18, Python ≥ 3.9.
  - `numpy` + `scipy` only for music; `faster-whisper` only for `align.py` (recommended).
- Google Chrome or Microsoft Edge. Set `CHROME_PATH` for anything else; or `npx playwright install chromium`.
- For generated narration, follow [ElevenLabs MCP setup](references/elevenlabs.md) and verify the connection
  with a voice lookup. The user signs in through OAuth. The recording browser needs access only to the target app.
- Supplied audio, silent cuts and music-only videos can proceed without an ElevenLabs account.
- Install commands per OS: `references/platforms.md`.

## 1. Plan (agree this with the user before recording)

### The target app: a hard gate — ask, don't assume
Before writing or running any recording, get **both** from the user, in chat, in their own words:
1. **Which install** — the exact base URL the videos will be recorded against (for AMP/KMP, the specific install or
   training tenant, e.g. `https://training.example-kingdom.org`). Never pick one from config files, `.env`, bookmarks,
   page text or an earlier session.
2. **Confirmation it holds only training/test data** — fictional people, no real members' names, emails, addresses,
   phone numbers or other personal data, and nothing that matters if the recording creates, edits or deletes records.

Do not record until both are answered. If the user says it's production or has real people's data, don't record against
it: suggest a training copy or test tenant. If anything on screen during recording looks like real personal data, stop
and ask. Restate the URL and the confirmation in the plan you show the user. For AMP/KMP specifics, read `references/amp.md`.

### The rest of the plan
- **Format:** phone (default; social, product pages): 1080×1920, a 390-px-wide mobile view with an address bar on top.
  Desktop (`--desktop`; docs, training, admin tools): 1920×1080.
- **One video or a series:** a series (e.g. training chapters) uses one `chapters/<name>.mjs` per video, recorded with
  `--ch=<name>`; output goes to `out/<name>/`. Keep each chapter’s markers, script, audio and timings in that folder.
- **Scenes:** an ordered list of what the viewer should see, one short idea each. These become `mark('…')` calls and,
  later, one script line per scene.
- **Signing in:** the user signs in themselves: `node save-login.mjs <login-url> state.json`, then record with
  `--state=state.json`. On a local dev host, test credentials from the project's own seed or fixture files may be used in
  the script instead. Never type real passwords. Keep `state.json` out of git.
- **Things you may fake for the video, and must disclose:** the drawn dropdown list (`choose()`), a fake phone photo
  picker (`pickPhoto()`), hidden banners or debug toolbars, rewritten responses via `page.route(...)`, trimmed load gaps.
- **Length:** 45–90 s for a reel; 1–2.5 min per training chapter. Plan about 2.5 spoken words per second of video.
- **Music or not:** training videos are usually narration only; promos get the music bed. Ask.

### Training deliverables

For training, follow [Training lessons](references/training.md) from planning through delivery.
Pair each task with a numbered screenshot PDF unless the user requests video only. Agree on a
representative video and guide before scaling up a series. Track capture, edit, guide and approval
separately. For AMP desktop lessons reuse the AMP Training layout there. Preserve other projects’
own styles. A silent training cut still needs written instructions, captions and a transcript.

## 2. Record
```bash
node "$S/new-reel.mjs" <reel-dir>     # copies the scripts, writes package.json and .gitignore, installs Playwright
```
(PowerShell: `node "$S\new-reel.mjs" <reel-dir>`, with `$S` replaced by the real path.) Put the reel folder
outside any repository, or make sure it's ignored: frames, takes and MP4s are large.

**Write the walkthrough** — the WALKTHROUGH section of `record.mjs`, or `chapters/<name>.mjs` files (example at the bottom
of `record.mjs`).
- First learn the real selectors by reading the app's code or opening it. Prefer role, label and `data-*` locators.
- Helpers, all in page CSS px:
  - `show(loc,{at,ms,pause,scroller})`: smooth-scroll an element into place. Set `HEADER_SEL` to the sticky header.
  - `tap(loc)`, `hover(loc)`: the visible touch dot. `tap(loc,{noClick:true})` shows a tap without clicking.
  - `choose(select,{label:'…'})`: native `<select>` popups never reach the screencast, so this draws the open list.
  - `suggest(input,'query',itemLocator)`: type into an autocomplete (e.g. Google Places `.pac-item`) and pick.
  - `drag([x,y],[x,y])`, `typeSlow(loc,text)`, `pickPhoto(input,src,file)`, `mark('Scene label')`.
- Leave reading time: 1.5–2.5 s `pause` on anything the viewer must read.
- **Wait on real app state**, not fixed sleeps: `waitForLoadState('networkidle')` then wait for a specific piece of the new
  content to be visible before a hold. Otherwise tabs and AJAX panels are recorded half-loaded or fading in.
- Do all setup (sign-in, seeding, dismissing cookie banners) **before** `start()`.
- `confirm()` dialogs are auto-accepted, which is one more reason the data must be training data.

**Run it:**
```bash
node record.mjs --url=https://app.example.org/feature [--desktop] [--ch=<chapter>] [--state=state.json] [--headed]
```
- On error it writes `fail.png`; look at it, fix the selector, re-run.
- Look at a few frames near each marker (read the jpgs in `frames/`) before going on.
- Slow server loads freeze the picture: `python trimgaps.py <dir>` shortens any still stretch over 6 s to 1.2 s and moves
  the markers. To keep an intended long hold, list it in `<dir>/keepgaps.json` as `[[from, to]]` raw seconds.
- Need more time on screen for a line? `python hold.py <dir> AT EXTRA` freezes the frame at raw second AT for EXTRA seconds.
- Re-recording resets data: if a chapter creates or cancels records, have the user reset the training data first.

## 3. Assemble
- Write `factors.json`, e.g. `{"Intro":1.2,"Fill the form":1.6}`. 1.2–1.6 reads naturally; above 2 looks rushed. Speed up
  typing and waiting, not results.
```bash
python speedups.py factors.json [--dir <dir>]       # prints where each scene lands in the faster cut
node header.mjs app.example.org header.png          # phone only
python assemble.py reel.mp4 [--dir <dir>] --speedups <dir>/speedups.json [--header header.png]
```
- Send the user the MP4 and get an OK on pacing before scripting.

## 4. Script and review ★
- Write `voiceover-script.md`: a table of *starts (from speedups.py) | on screen | line*, one line per scene. Budget about
  2.5 words/s of the scene's length. Plain spoken sentences; lead with what the viewer can do.
- Under the table, the exact **TTS text**: lines separated by blank lines, spelled for speech ("example dot org",
  "R S V P", prices as words). Also keep the **display text** (as viewers should read it) for captions.
- `lines.json`: the scene label each line starts on, in order.
- Review names, prices, roles and feature labels with the user. For generated speech, confirm the voice,
  model and take count. Explain the credit cost and wait for approval of the script and paid generation.
- Reread edits. Save `tts.txt` with the spoken text and `display.txt` with caption text, one paragraph per
  scene separated by blank lines. Match their order and count to `lines.json`.

## 5. Voice-over via ElevenLabs MCP
Follow [the ElevenLabs instructions](references/elevenlabs.md) for the tool calls and [save_take.py](scripts/save_take.py)
for downloading. Match the requested voice exactly, request one take unless more were approved, and save the
flow and session IDs. Poll that request and retrieve completed audio on the reel host as `vo-take1.mp3`.
Recover an interrupted download from the same generation. Never repeat a paid call to recover a file.
For supplied audio, use the approved local file in place of `vo-take1.mp3` and skip generation.

## 6. Mix, check line placement, captions ★
Use the selected take consistently in all three commands. If `faster-whisper` is unavailable, omit the first command and `--cuts`. Run them from the reel folder and pass the
chapter’s `--dir` to `vo_mix.py` when its markers are in a subdirectory.
```bash
python align.py --vo vo-take1.mp3 --text tts.txt                  # prints cut points (needs faster-whisper)
python vo_mix.py --video reel.mp4 --vo vo-take1.mp3 --lines lines.json --dir <dir> --speedups <dir>/speedups.json --cuts <cuts> --timing-out timing.json --out reel-vo.mp4 [--music bed.wav]
python captions.py --script display.txt --timing timing.json --vo vo-take1.mp3 --out reel --title "Video title"
```
- **Line placement:** without `--cuts`, `vo_mix.py` cuts the take at its N−1 longest pauses. That fails when a line has a
  long pause inside it: the narration then runs a sentence ahead of the screen. `align.py` transcribes the take, matches
  the words to the script, and snaps each cut to the nearest real pause; lines matched under 60% are flagged to check by
  ear. Use it whenever it's installed.
- `vo_mix.py` warns when a line starts late or runs past the next scene. Fix by shortening the line, lowering that scene's
  speed factor, or `hold.py`.
- **Music** (optional): `python music.py <video-seconds> bed.wav` — an original synthesized bed, no licensing questions.
  Voice −15 LUFS; bed −24 LUFS ducked under the voice; −26 LUFS music-only (`--music-lufs`, `--vo-lufs`).
- **Captions:** `captions.py` writes `reel.srt` (timed, two 42-character rows per cue) and `reel.txt` (transcript).
  YouTube Studio: Subtitles → Add language → Upload file → With timing (.srt), or Without timing (.txt).
- **Web copies** for sharing: `ffmpeg -i reel-vo.mp4 -c:v libx264 -preset slow -crf 27 -c:a copy -movflags +faststart reel-web.mp4`.
- Sharing with reviewers: `references/sharing.md`.

## 7. Training guide and review set

Run [guide.mjs](scripts/guide.mjs) with reviewed frames and written steps as described in
[Training lessons](references/training.md). Recheck screenshots and timing after edits, update the
series tracker, and test the review and download links on the chosen sharing route.

## Report honestly
- Report the placement checks you ran and any credits reported by ElevenLabs. Ask the user to listen to the selected take.
- List deliverables with paths and durations.
- List everything faked for the video (drawn dropdowns, hidden banners, trimmed gaps, holds) and any training data the
  recording created or changed.

## Gotchas learned the hard way
- **Window size:** headless Chrome won't go under 500 px wide, so the phone view is an emulated 390-px viewport inside a
  500-px window, captured at device scale 1080/390. The recorder checks the first frame's shape and exits with code 2.
- **Variable frame timing:** frames arrive only on repaint; `assemble.py` turns timestamps into durations.
- **Markers** use the wall clock, so a scene marked after a still stretch starts at the right moment.
- **WebGL/3D** needs `--use-angle=swiftshader` (already set); expect it to be slower.
- **Mouse input:** use the helpers, not raw `page.mouse`, so the dot shows and navigating taps don't crash the script.
- **File inputs:** set them with `setInputFiles` after a visible tap; `pickPhoto` fakes a phone picker.
- **Large files:** keep frames, takes and MP4s out of git.

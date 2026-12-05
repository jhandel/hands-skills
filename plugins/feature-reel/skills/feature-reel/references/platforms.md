# Running the pipeline on Windows, macOS and Linux

All scripts are plain Node.js and Python and work the same on every OS. What differs is installing the tools, the shell
syntax, and the Python launcher.

## Install the tools

| | Windows (PowerShell or Terminal) | macOS (Homebrew) | Linux (Debian/Ubuntu) |
| --- | --- | --- | --- |
| ffmpeg + ffprobe | `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `sudo apt install ffmpeg` |
| Node.js ≥ 18 | `winget install OpenJS.NodeJS.LTS` | `brew install node` | `sudo apt install nodejs npm` (or nodesource / nvm for a recent version) |
| Python ≥ 3.9 | `winget install Python.Python.3.12` | `brew install python` | usually present: `python3` |
| Chrome | `winget install Google.Chrome` (Edge also works and is preinstalled) | `brew install --cask google-chrome` | Google's .deb, or `npx playwright install chromium` |
| numpy + scipy (music only) | `py -m pip install numpy scipy` | `python3 -m pip install numpy scipy` | `sudo apt install python3-numpy python3-scipy` |
| faster-whisper (align.py) | `py -m pip install faster-whisper` | `python3 -m pip install faster-whisper` | `python3 -m pip install faster-whisper` (in a venv if pip refuses) |

- After a `winget` install, **open a new terminal** (and restart Claude Code) so the new PATH is picked up. Check with
  `ffmpeg -version`, `node -v`, and the Python launcher below.
- faster-whisper downloads its speech model (~150 MB for `base.en`) on first use and runs on the CPU; an NVIDIA GPU is used
  automatically if CUDA is set up. A warning about `HF_TOKEN` is harmless.

## Python launcher
- macOS/Linux: `python3`.
- Windows: `py` (the Python launcher) is the reliable one. `python3` and sometimes `python` can open the Microsoft Store
  instead of running Python; if a command prints nothing or mentions the Store, use `py`. Turn off the Store aliases in
  Settings → Apps → Advanced app settings → App execution aliases if needed.

## Shell differences
Claude Code on Windows runs its Bash tool in Git Bash, so most commands in SKILL.md work as written there. When the user runs
commands themselves in PowerShell or cmd:

| Need | bash / zsh / Git Bash | PowerShell | cmd |
| --- | --- | --- | --- |
| One-off environment variable | `CHROME_PATH=/path/chrome node record.mjs` | `$env:CHROME_PATH="C:\path\chrome.exe"; node record.mjs` | `set CHROME_PATH=C:\path\chrome.exe && node record.mjs` |
| Skill scripts folder (hand-copied install; a plugin install uses the skill's base directory) | `~/.claude/skills/feature-reel/scripts` | `$env:USERPROFILE\.claude\skills\feature-reel\scripts` | `%USERPROFILE%\.claude\skills\feature-reel\scripts` |
| Downloads folder | `~/Downloads` | `$env:USERPROFILE\Downloads` | `%USERPROFILE%\Downloads` |
| Move a take | `mv ~/Downloads/ElevenLabs_*.mp3 .` | `Move-Item $env:USERPROFILE\Downloads\ElevenLabs_*.mp3 .` | `move %USERPROFILE%\Downloads\ElevenLabs_*.mp3 .` |

- Prefer the scripts' flags over environment variables: `record.mjs --url=… --state=…` works in every shell.
- Quote paths with spaces (`"C:\Users\Jane Doe\reels"`). Forward slashes work in paths for Node, Python and ffmpeg on
  Windows too.
- Line continuation: `\` in bash, `` ` `` in PowerShell, `^` in cmd. Or keep commands on one line.

## Browser
`browser.mjs` tries, in order: `CHROME_PATH`, installed Google Chrome, Microsoft Edge, Playwright's own Chromium. Typical
Chrome paths if `CHROME_PATH` is needed:
- Windows: `C:\Program Files\Google\Chrome\Application\chrome.exe`
- macOS: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
- Linux: `/usr/bin/google-chrome` or `/usr/bin/chromium`

## When Chrome and the reel folder are on different machines
If Claude Code runs on a remote Linux box but the user's Chrome (with Claude in Chrome and ElevenLabs) is on their own
Windows or Mac computer, ElevenLabs downloads land in the user's Downloads folder, not the reel folder. Ask the user to copy
them over (`scp`, a shared folder, or drag-and-drop into the remote editor), and say exactly which files and where.

## Text encoding
The Python scripts read and write UTF-8 and force UTF-8 console output, so names with accents (Eiríkr) and symbols
(×, ⚠) work in the Windows console. If an older copy of a script crashes with `UnicodeEncodeError`, set
`PYTHONUTF8=1` for that run.

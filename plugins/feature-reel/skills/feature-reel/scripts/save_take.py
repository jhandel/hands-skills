"""Save one ElevenLabs MCP speech result from stdin. Requires ffmpeg and ffprobe."""

import argparse
from http.client import HTTPException
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def select_url(text, generation_id):
    if text.startswith("https://"):
        if generation_id:
            raise ValueError("Use --generation-id with a structured result.")
        return text
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("Supply the structured MCP result or signed audio URL on stdin.") from None
    rows = result.get("generations") if isinstance(result, dict) else None
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Expected an MCP result containing generations.")
    if generation_id:
        rows = [r for r in rows if (r.get("generation_id") or r.get("id")) == generation_id]
    if len(rows) != 1:
        raise ValueError("Select exactly one take with --generation-id.")
    row = rows[0]
    if row.get("status") != "completed" or row.get("modality") != "audio":
        raise ValueError("The selected generation must be completed audio.")
    url = row.get("content_url") or row.get("full_res_url")
    if not isinstance(url, str):
        raise ValueError("Retrieve a fresh audio link with creative_get_generations.")
    return url


def download(url, path):
    try:
        parts = urlsplit(url)
        domain = "elevenlabsusercontent.com"
        host = parts.hostname or ""
        valid = (parts.scheme == "https" and parts.port in (None, 443)
                 and parts.username is None and parts.password is None
                 and (host == domain or host.endswith("." + domain)))
    except ValueError:
        valid = False
    if not valid:
        raise ValueError("Expected an HTTPS link on elevenlabsusercontent.com.")
    try:
        with build_opener(NoRedirect()).open(url, timeout=60) as response:
            with path.open("wb") as output:
                shutil.copyfileobj(response, output)
    except HTTPError as exc:
        raise ValueError(f"HTTP {exc.code}. Refresh the link with creative_get_generations.") from None
    except (HTTPException, OSError, ValueError) as exc:
        # Exception details may include the signed URL.
        raise ValueError(f"Download failed ({type(exc).__name__}). Check connectivity and disk space.") from None


def verify(source, folder):
    # Restrict FFmpeg to local audio formats. Never follow playlists from a download.
    local = ["-v", "error", "-protocol_whitelist", "file", "-format_whitelist",
             "mp3,wav,flac,ogg,aac,mov,mp4,m4a,3gp,3g2,mj2"]
    probe = subprocess.check_output(
        ["ffprobe", *local, "-show_entries", "stream=codec_type,codec_name:format=format_name", "-of", "json", source],
        stderr=subprocess.DEVNULL,
    )
    info = json.loads(probe)
    streams = info.get("streams", [])
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if len(audio) != 1:
        raise ValueError("Expected a single audio stream.")
    decode = ["ffmpeg", "-nostdin", "-xerror", *local, "-i", source, "-map", "0:a:0"]
    if info["format"]["format_name"] == "mp3" and len(streams) == 1:
        subprocess.run([*decode, "-f", "null", "-"], check=True, stderr=subprocess.DEVNULL)
        return source
    mp3 = folder / "converted.mp3"
    subprocess.run([*decode, "-c:a", "libmp3lame", "-q:a", "2", mp3],
                   check=True, stderr=subprocess.DEVNULL)
    return mp3


def save(url, target):
    if target.suffix.lower() != ".mp3":
        raise ValueError("Choose a .mp3 destination.")
    if target.exists() or target.is_symlink():
        raise FileExistsError("Take already exists. Choose another name or archive the previous round.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        folder = Path(tmp)
        source = folder / "download"
        download(url, source)
        mp3 = verify(source, folder)
        seconds = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", mp3], stderr=subprocess.DEVNULL,
        ))
        if not math.isfinite(seconds) or seconds <= 0:
            raise ValueError("The clip has no playable duration.")
        # Exclusive creation protects against another process saving the same take.
        dest = target.open("xb")
        try:
            with dest, mp3.open("rb") as src:
                shutil.copyfileobj(src, dest)
        except BaseException:
            target.unlink(missing_ok=True)
            raise
    print(f"Saved {target} ({seconds:.2f} s)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="New MP3 path, e.g. out/intro/vo-take1.mp3")
    parser.add_argument("--generation-id", help="Select a take from a multi-result response")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        text = sys.stdin.buffer.read().decode("utf-8-sig").strip()
        save(select_url(text, args.generation_id), args.target)
    except subprocess.CalledProcessError:
        parser.exit(1, "Audio validation failed. Check the selected file and FFmpeg installation.\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()

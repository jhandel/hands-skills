# Sharing videos with reviewers

## Files to hand over
- Full quality: the `*-vo.mp4` (or narration-only) cut of each video.
- Web copies (much smaller, fine for review): `ffmpeg -i in.mp4 -c:v libx264 -preset slow -crf 27 -c:a copy -movflags +faststart out.mp4`.
- Captions: `<name>.srt` (YouTube "With timing") and `<name>.txt` transcript ("Without timing"). YouTube wants the `.srt`
  file itself, not a zip.
- Give files clear numbered names (`01-quick-create.mp4`, `02a-…`) that match the chapter list reviewers see.

For training, include the matching screenshot PDF, transcript, captions and the series tracker.
For remote review, use an authorized destination reachable from the viewer’s computer. Offer
streaming playback, direct downloads and a ZIP containing only deliverables. Keep the source
workspace, state files, scripts and raw takes outside the shared directory. Test the actual URL,
byte ranges for seeking, playback and downloaded files. A local check alone cannot establish
reachability from another computer. Keep private review material private when troubleshooting.

## Local review
In Codex or Claude Code, link or attach the finished files using the client’s available file tools. For a remote
recording host, make the location clear and confirm that the reviewer can reach it. Keep expiring ElevenLabs
audio links private. Ask before publishing a video or inviting reviewers.

## A review page as a Claude artifact (optional, Claude only)
A page with a `<video>` per chapter, a short description, and download buttons works well for review rounds. Things that
were learned the hard way:
- Plain `<a href download>` links don't download inside the artifact viewer. Use the `downloads` capability
  (`claude.use("downloads")`, `save({filename, data})`); load the `artifact-capabilities` skill first.
- The downloads allowlist includes mp4, txt and zip but **not** srt or vtt. Offer captions zipped, or show the caption text
  on the page with a "Select all" button so anyone can copy it into a `.srt` file.
- Artifact files can't be `.zip`; build zips in the page (a small store-only zip writer is enough for text files).
- People opening a shared link may not get download permission (signed out, an app that can't save files, or they turned
  downloads off). Design for that: keep "Open in a new tab" for videos, show captions and transcripts as text on the page,
  and when the `permissions` state for downloads is `denied`, offer a button that calls `permissions.manage()`.
- Changing who can see the page is done by the user from the page's Share menu, not by Claude.

## Somewhere other than an artifact
For full-quality files or reviewers without claude.ai, a shared Google Drive, OneDrive or Dropbox folder is simplest. Say
which folder holds what, and don't upload anywhere the user didn't name.

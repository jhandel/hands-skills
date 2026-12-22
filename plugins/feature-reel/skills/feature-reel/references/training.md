# Training lessons

## Plan a series

Give each lesson one outcome, one starting screen and a visible success check. Use the
same example across lessons when possible. Record each role with the appropriate test
account, identify handoffs and distinguish an intermediate response from final completion.
When a written guide needs a different screenshot, first look for a better frame in the
existing take. Avoid repeating actions that change records just to obtain a still.

Maintain a tracker in the working folder. A table or CSV with these columns works well.

| ID | Outcome | Role | Capture | Video | PDF | Review | Files or blocker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Find a request | Reviewer | Recorded | Draft | Draft | Pending | 01-find-a-request |

Update it after each edit or review. Mark a lesson approved only after the user agrees.
Keep a separate private log of data changes and production choices. Share only the
deliverables the user intended to release. See [review and download options](sharing.md).

## Step-by-step guide

Run the scripts from the workspace prepared by `new-reel.mjs`. Use current Playwright
(1.49 or later) and Chromium. These exports run offline. Place a lesson JSON file beside
the selected frames, or give paths relative to that JSON file. Use local PNG or JPEG
images. Choose a clear, settled frame after each important action. Exclude credentials,
personal data, loading placeholders, stray tooltips and failures unrelated to the lesson.

Write for a reader who may never play the video. Give the exact entry point, controls and
consequence of each choice. Include any prerequisites and recovery advice. Describe the
visible evidence in the alternative text. Keep the instructions concise enough to fit on
one landscape page with the screenshot. A step can name a different role at a handoff.

```json
{
  "series": "AMP training",
  "number": "01",
  "title": "Find a request",
  "role": "Reviewer",
  "result": "The source record matches the request you opened.",
  "badge": "badge.png",
  "intro": ["Find a", "request"],
  "steps": [
    {
      "at": 3.5,
      "label": "Requests",
      "heading": "Find the pending request",
      "text": "Under Action Items, open My Approvals. Match the request and the requester.",
      "image": "frames/00021.jpg",
      "alt": "Pending Action Items lists each request with a Details button."
    },
    {
      "at": 12,
      "label": "Details",
      "heading": "Check the original record",
      "text": "Open Details on that row. Choose View Source and check the name before you respond.",
      "image": "frames/00089.jpg",
      "alt": "The expanded request includes a View Source link."
    }
  ]
}
```

```sh
node guide.mjs lesson.json 01-find-a-request.pdf
node guide.mjs series.json handbook.pdf
```

The PDF requires `title`, `role`, `result` and a nonempty `steps` list with `heading`,
`text`, `image` and `alt` for every step. The remaining keys are optional for PDFs.
Use an ordered array of lessons in `series.json` for a combined handbook, with image
paths relative to that file. Split steps if the renderer reports overflow. Check page
count, reading order, text selection, labels, image clarity and the final result in
the exported PDF. Pair it with the same numbered MP4, SRT and TXT files.

## AMP Training layout

Use the direct, one-task walkthrough of the Gatherings lessons with the visual framing
of the AMP 1.6 demo. Keep the original app legible, fit the whole screen and avoid
covering controls. The left column carries the supplied Ansteorra populace badge, lesson
number, active role and short step labels. A ring, bold text and gold highlight mark the
current step. Place elapsed time, a progress line and up to two caption lines below the app.
Use the existing gold pointer or a visible click cue. Keep the role label accurate throughout.
Use a short outcome title and leave the result visible long enough to verify. Default to no
music for training. Follow the normal approval process before adding narration.

Use the supplied badge PNG locally. The renderer includes no kingdom artwork. Install
Ubuntu and P052 fonts and FFmpeg with libass, drawtext and libx264. For this preset,
provide a two-line `intro`, a `number` string, `badge` and one to ten steps. Each needs a
short `label` and the `at` time in seconds in the **edited video**, including intro time.
Reserve the first 3–4 seconds for the title on a settled opening screen. The first step
starts when that title ends. Match the same step boundaries in the PDF and video.

```sh
node amp-training.mjs lesson.json clean.mp4 timed.srt 01-find-a-request.mp4
```

The input is a paced desktop cut with optional mixed audio and no existing overlays or
burned captions. Use a synchronized SRT from the final timing, including for silent
lessons. The renderer writes a new 1920 × 1080 H.264 MP4 at 24 fps. It applies the dark
teal background, gold (#ffbd18), paper (#fcf9ef) and mint (#96d9ca) accents, timer,
step list and open captions. Check the intro, role changes, long captions and final
state. Retain the clean master and sidecar captions for revisions.

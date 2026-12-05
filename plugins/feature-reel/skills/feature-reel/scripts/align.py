"""Find where each script line starts in a voice-over take by transcribing it, and print cut points for vo_mix.py --cuts.
Pause detection (vo_mix.py's default) cuts at the longest silences, which goes wrong when a line has a long pause inside
it or two lines run together: the narration then drifts a sentence ahead of the screen. This matches the words instead.

   pip install faster-whisper            (the first run downloads the speech model, about 150 MB)
   python align.py --vo vo-take1.mp3 --text tts.txt [--model base.en] [--out cuts.txt]

tts.txt: the exact text given to the TTS, one script line per paragraph (blank line between), in order.
Prints the cuts (comma-separated seconds where each line starts) and a match score per line; scores under 60% are flagged.
Then:  python vo_mix.py ... --cuts <printed cuts>"""
import functools, sys
open = functools.partial(open, encoding='utf-8')
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding='utf-8', errors='replace')
import argparse, re
from difflib import SequenceMatcher

ap = argparse.ArgumentParser()
ap.add_argument('--vo', required=True); ap.add_argument('--text', required=True)
ap.add_argument('--model', default='base.en', help='faster-whisper model: tiny.en, base.en, small.en, medium.en … (bigger = slower, more exact)')
ap.add_argument('--out', help='also write the cuts to this file')
a = ap.parse_args()

try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit('needs faster-whisper:  pip install faster-whisper   (Windows: py -m pip install faster-whisper)')

lines = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', open(a.text).read()) if p.strip()]
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
script, owner = [], []          # every script word, and which line it belongs to
for i, ln in enumerate(lines):
    for w in re.split(r'[\s—–-]+', ln):
        if norm(w): script.append(norm(w)); owner.append(i)
first = [owner.index(i) for i in range(len(lines))]

print(f'transcribing {a.vo} with {a.model} …', file=sys.stderr)
model = WhisperModel(a.model, device='auto', compute_type='int8')
# Decode with ffmpeg (16 kHz mono float), not faster-whisper's own loader, which breaks with some PyAV versions.
import subprocess, numpy as np
pcm = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a.vo, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
segments, _ = model.transcribe(np.frombuffer(pcm, np.float32), word_timestamps=True, language='en' if a.model.endswith('.en') else None)
words = [(w.start, w.end, norm(w.word)) for s in segments for w in (s.words or []) if norm(w.word)]
if not words: sys.exit('no speech found in the take')
heard = [w for _, _, w in words]

# Whisper's word times can be a few tenths early or late: cut in the middle of the longest real pause near the boundary.
sd = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.vo, '-af', 'silencedetect=noise=-36dB:d=0.05', '-f', 'null', '-'],
                    capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
quiet = list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)', sd)], [float(x) for x in re.findall(r'silence_end: ([\d.]+)', sd)]))
def snap(end_prev, start_next, slack=0.6):
    near = [(min(e, start_next + slack) - max(s, end_prev - slack), s, e) for s, e in quiet if s < start_next + slack and e > end_prev - slack]
    if not near: return round((end_prev + start_next) / 2, 2)
    _, s, e = max(near); return round((s + e) / 2, 2)

# Map script words to heard words.
match = {}
for blk in SequenceMatcher(None, script, heard, autojunk=False).get_matching_blocks():
    for k in range(blk.size): match[blk.a + k] = blk.b + k

cuts, prev, report = [0.0], -1, []
for i in range(len(lines)):
    idx = [j for j in range(len(script)) if owner[j] == i]
    hits = [j for j in idx if j in match]
    report.append((i, len(hits) / len(idx)))
    if i == 0:
        prev = match[hits[-1]] if hits else prev; continue
    if not hits:
        cuts.append(None); continue
    # the heard word where this line starts: the first matched word, stepped back over unmatched leading words
    j0 = hits[0]; start = max(prev + 1, match[j0] - (j0 - first[i]))
    start = min(start, len(words) - 1)
    end_prev = words[start - 1][1] if start > 0 else 0.0
    cuts.append(snap(end_prev, words[start][0]))
    prev = match[hits[-1]]

# Lines with no matched words: split the gap between their neighbours evenly.
for i, c in enumerate(cuts):
    if c is None:
        lo = cuts[i - 1]; k = i
        while k < len(cuts) and cuts[k] is None: k += 1
        hi = cuts[k] if k < len(cuts) else words[-1][1]
        cuts[i] = round(lo + (hi - lo) / (k - i + 1), 2)

for (i, score), c in zip(report, cuts):
    flag = '  <-- check by ear' if score < 0.6 else ''
    print(f'line {i + 1:>2} at {c:7.2f}s  matched {score:4.0%}  {lines[i][:60]}{flag}', file=sys.stderr)
out = ','.join(f'{c:.2f}' for c in cuts)
if a.out: open(a.out, 'w').write(out + '\n')
print(out)
